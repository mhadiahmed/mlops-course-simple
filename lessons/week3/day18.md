# Day 18 — CD Gates, Version Pinning, and Rollback

**Time:** ~6 hours · **You need:** Day 17 (CI), Week 2 (MLflow registry, accuracy, ROC-AUC, threshold). Your model: accuracy 0.793, ROC-AUC 0.773.

## 1. The idea

CI checks your code.
Today you learn the next step: deciding if a model may go to production.

New words first.

- **CD**: short for Continuous Delivery (or Deployment). It means: after checks pass, the new version is released in a controlled, automatic way.
- **Deploy**: to put a version into use, so real users get answers from it.
- **Gate**: a rule that must pass before deploy. Example gate: "ROC-AUC must be at least 0.75". If the rule fails, deploy stops. DevOps analogy: a gate is like a health check before traffic moves to a new server. Unhealthy, no traffic.
- **Metric gate**: a gate on model quality numbers, like accuracy and ROC-AUC.
- **Version pinning**: deploying one exact, named version. Example: model version `3`, image `churn-api:0.2`. Pinning means you never deploy "latest". "Latest" can change without you knowing. An exact version never changes.
- **Rollback**: going back to the previous version when the new version is bad. Rollback is not fixing forward under pressure. Rollback is redeploying the last known good version.
- **Canary**: deploy the new version to a small part of traffic first. Example: 5% of requests. Watch it. If it is healthy, increase slowly. The name comes from canary birds in mines: a small early warning.
- **Shadow**: send a copy of real traffic to the new version, but do not use its answers. Users still get answers from the old version. You compare the two versions safely.

The full flow looks like this:

```text
train -> evaluate -> gate check -> deploy pinned version -> watch -> rollback if bad
```

Three rules to remember:

1. **No gate, no deploy.** A model with bad metrics never reaches users.
2. **Pin every version.** Model version and image tag are exact names, written down.
3. **Rollback must be boring.** If rollback is hard, you will fear deploying. Keep the previous image. Redeploy it. Done.

Why a gate below your current metrics?
Your model has accuracy 0.793 and ROC-AUC 0.773.
A gate of accuracy ≥ 0.78 and ROC-AUC ≥ 0.75 allows small normal variation between training runs.
But it blocks a truly bad model, for example accuracy 0.70.
The exact numbers are a team decision. The habit is the lesson: decide the minimum before you train, not after you see the result.

Today there is no cloud account and no real production.
"Deploy" today means: run the chosen image version locally, with the version written in a deploy log.
The thinking is real. The scale is small. That is correct for learning on 8GB RAM.

## 2. Worked example

This example is pure Python. It checks a gate.
Your exercise later will turn this idea into a file in your project, with tests.

```python
metrics = {"accuracy": 0.793, "roc_auc": 0.773}
gate = {"accuracy": 0.78, "roc_auc": 0.75}

failed = []
for name, minimum in gate.items():
    if metrics[name] < minimum:
        failed.append(name)

if failed:
    print("FAIL:", failed)
else:
    print("PASS: model can be deployed")
```

Line by line:

- `metrics` holds the measured numbers of the trained model.
- `gate` holds the minimum allowed numbers.
- The loop checks each metric against its minimum.
- If a metric is below its minimum, its name goes into `failed`.
- At the end: empty `failed` means pass. Non-empty means fail, and you see which metric failed.

Exact output:

```text
PASS: model can be deployed
```

Now change one number. A worse model:

```python
metrics = {"accuracy": 0.76, "roc_auc": 0.773}
failed = [name for name, minimum in gate.items() if metrics[name] < minimum]
print("FAIL:", failed) if failed else print("PASS")
```

Exact output:

```text
FAIL: ['accuracy']
```

Accuracy 0.76 is below the gate minimum 0.78. Deploy stops.
The message names the failed metric. A good gate explains itself.

## 3. Your turn

Work inside `project/` for all steps.
Run each step. Check the output. Then go to the next step.
RAM rule: Colima is needed only in Step 5. Start it then, stop it after.

### Step 1 — Write the gate function (~60 minutes)

Create `src/churn_platform/gate.py`:

```python
"""Metric gate: decide if a model is good enough to deploy."""

import json
import sys

MINIMUMS = {"accuracy": 0.78, "roc_auc": 0.75}


def check_gate(metrics: dict, minimums: dict | None = None) -> list[str]:
    """Return the names of metrics that are below their minimum.

    An empty list means the model passed the gate.
    """
    minimums = minimums or MINIMUMS
    failed = []
    for name, minimum in minimums.items():
        value = metrics.get(name)
        if value is None or value < minimum:
            failed.append(name)
    return failed
```

Read it carefully:

- `MINIMUMS` is the gate, in one place. Changing the gate means changing one line, in code review, on purpose.
- `metrics.get(name)` returns `None` if the metric is missing.
- Missing metric means fail. No measurement, no deploy. This is an important safety rule.
- The function returns a list of failed names. Empty list means pass.
- The `json` and `sys` imports are not used yet. Step 2 uses them. Do not run lint between Step 1 and Step 2, or Ruff will report unused imports.

### Step 2 — Add a command-line check (~45 minutes)

Add this to the bottom of `gate.py`. The `json` and `sys` imports are already at the top of the file from Step 1:

```python
def main() -> int:
    with open("metrics.json") as f:
        metrics = json.load(f)
    failed = check_gate(metrics)
    if failed:
        print(f"FAIL: below gate: {failed}")
        return 1
    print("PASS: model can be deployed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

New idea: **exit code**.
Every program ends with a number. `0` means success. Any other number means failure.
CI and CD systems read the exit code. Exit code 1 stops the pipeline.
This is how your gate will block a deploy: print the reason, exit 1.

Create `project/metrics.json` with your real Week 2 numbers:

```json
{"accuracy": 0.793, "roc_auc": 0.773}
```

If your Week 2 run gave slightly different numbers, use your numbers.

Run after this step, from `project/`:

```bash
PYTHONPATH=src python -m churn_platform.gate
echo $?
```

Expected output:

```text
PASS: model can be deployed
0
```

`echo $?` prints the exit code of the last command.

Now test the fail path. Temporarily change accuracy to `0.70` in `metrics.json`. Run again.
Expected output shape:

```text
FAIL: below gate: ['accuracy']
1
```

Restore your real numbers after this test.

### Step 3 — Test the gate with pytest (~45 minutes)

Create `tests/test_gate.py`:

```python
from churn_platform.gate import check_gate


def test_good_model_passes():
    assert check_gate({"accuracy": 0.793, "roc_auc": 0.773}) == []


def test_bad_accuracy_fails():
    assert check_gate({"accuracy": 0.70, "roc_auc": 0.773}) == ["accuracy"]


def test_missing_metric_fails():
    assert check_gate({"accuracy": 0.793}) == ["roc_auc"]
```

Run after this step:

```bash
PYTHONPATH=src pytest tests/test_gate.py -q
```

Expected output shape: `3 passed`. Your time value will differ.

Also add `metrics.json` and the new files to Git, and push.
CI from Day 17 should stay green. The gate code is now protected by CI.

### Step 4 — Pin versions and write the deploy log (~30 minutes)

Create `notes/deploy-log.md`:

```markdown
# Deploy log

| Date | Image | Model version | Accuracy | ROC-AUC | Gate | Note |
|---|---|---|---|---|---|---|
| (today) | churn-api:0.1 | dev | 0.793 | 0.773 | PASS | first local deploy |
```

Use your real date and numbers.
This table is your memory of what ran, when, with which model.
In a real team this log lives in the deployment system.
The habit is the same: every deploy is written down with exact versions.
Never write "latest" in this table.

### Step 5 — Practice rollback (~60 minutes)

Rollback practice needs two image versions.
You have `churn-api:0.1` from Day 16.
Build a `0.2` with a visible change: set `MODEL_VERSION=0.2` in the Dockerfile `ENV` line.

```bash
colima start --cpu 2 --memory 3
docker build -t churn-api:0.2 .
docker run --rm -d -p 8000:8000 --memory=1g --name churn-api churn-api:0.2
curl http://127.0.0.1:8000/health
```

Expected output shape:

```json
{"status":"ok","model_version":"0.2"}
```

Now pretend `0.2` is bad. Roll back to `0.1`:

```bash
docker stop churn-api
docker run --rm -d -p 8000:8000 --memory=1g --name churn-api churn-api:0.1
curl http://127.0.0.1:8000/health
```

Expected output shape:

```json
{"status":"ok","model_version":"0.1"}
```

That is rollback. No code change. No rebuild. Just redeploy the previous pinned version.
This works only because you kept the old image and knew its exact tag.

Add both rows to `notes/deploy-log.md`: deploy `0.2`, then rollback to `0.1`, with a note.

Stop everything:

```bash
docker stop churn-api
colima stop
```

### Step 6 — Canary and shadow, on paper (~30 minutes)

You will not run canary or shadow today. You need real traffic for that.
Write in `notes/day18.md`, in your own simple words:

- Canary: who gets the new version, and what do you watch?
- Shadow: who gets the new version's answers? (Answer: nobody. You only compare.)
- When is shadow safer than canary?
- When is canary better than shadow? (Hint: shadow never tests real user reaction.)

Also sketch, on paper, where the gate step would go in a CD workflow:
after tests, before deploy. The deploy job runs only if the gate job exits with code 0.

## 4. Check yourself

- `PYTHONPATH=src python -m churn_platform.gate` prints PASS and exits 0 with your real metrics.
- With accuracy `0.70`, it prints FAIL, names `accuracy`, and exits 1.
- `pytest tests/test_gate.py -q` shows 3 passed.
- `notes/deploy-log.md` has exact image tags and model versions. No "latest" anywhere.
- You rolled back from `churn-api:0.2` to `churn-api:0.1` and `/health` proved it.
- Container and Colima are stopped.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

The Day 15–18 checks should pass.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If `python -m churn_platform.gate` says `No module named churn_platform`, you forgot `PYTHONPATH=src` or you are not in `project/`.

If it says `FileNotFoundError: metrics.json`, the file must be in `project/`, next to where you run the command. The gate opens `metrics.json` relative to the current folder.

If `echo $?` prints 0 after a FAIL, you ran another command between the gate and `echo`. `$?` always shows the last command only. Run them one after the other.

If `docker run` says the name `churn-api` is already in use, an old container is still running. Run `docker stop churn-api` first. One container at a time.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"A model is deployed only if it passes a metric gate, versions are pinned exactly, and rollback means redeploying the previous known-good version."

## Done when

- [ ] `src/churn_platform/gate.py` exists with `check_gate` and a CLI that exits 0 or 1
- [ ] Gate passes with real metrics and fails with a bad metric
- [ ] `tests/test_gate.py` passes and CI stays green
- [ ] `notes/deploy-log.md` records pinned versions, no "latest"
- [ ] Rollback from `0.2` to `0.1` is practiced and logged
- [ ] Canary and shadow are explained in `notes/day18.md`
- [ ] Container and Colima are stopped
