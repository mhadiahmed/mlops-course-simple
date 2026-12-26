# Checkpoint submissions

Do not send daily exercises. Check yourself locally first:

```bash
python checks/run_checks.py --week 1
```

Send Abbass only these weekly packages.
Paste text or attach files in chat.
Each review checks: correctness, code quality, interview readiness.

## Checkpoint 1 — after Day 7

Send:

- Your Week 1 exercise files from `project/exercises/`
  (exploration, split, baseline, first model, pipeline, thresholds)
- `project/notes/day01-observations.md` and your Week 1 notes
- Output of `python checks/run_checks.py --week 1`
- Your threshold choice, in 3–5 sentences:
  which threshold, and why? Cheap offer vs expensive offer?

Abbass checks: primer skills are solid, split is correct and seeded,
baseline and accuracy trap understood, pipeline is correct,
metrics and threshold trade-off can be explained simply.

## Checkpoint 2 — after Day 14

Send:

- `project/src/churn_platform/` folder (zip it)
- `pytest` output
- MLflow run comparison (screenshot or exported table):
  at least 3 runs with parameters and metrics
- Your promotion note: which model version, why, rollback plan
- Output of `python checks/run_checks.py --week 2`

Abbass checks: project structure, data validation contract,
reproducibility, MLflow tracking and registry use,
promotion thinking, test quality.

## Checkpoint 3 — after Day 21

Send:

- `project/src/churn_platform/api.py`
- `project/Dockerfile`
- GitHub Actions workflow file + link to a green run
- Rollback runbook (short markdown in `project/notes/`)
- `curl` outputs for `/health` and `/predict`
- Latency and memory numbers from Day 21
- Output of `python checks/run_checks.py --week 3`

Abbass checks: serving contract, input validation, image size and
memory limits, CI quality, CD gate, observability, measured latency.

## Checkpoint 4 — after Day 28

Send:

- `project/k8s/` manifests (if you did optional Kubernetes)
- `project/terraform/` folder
- Cloud map note from Day 24
- Drift results from Day 26 (PSI numbers + your decision)
- Retraining playbook from Day 27
- Security and cost audit from Day 28
- Output of `python checks/run_checks.py --week 4`

Abbass checks: platform reasoning, cost safety, drift thresholds,
retraining guardrails, security basics.

## Final checkpoint — after Day 30

Send:

- GitHub repo link
- Project README
- Resume (PDF or text)
- 10 interview questions with your written answers
- Application tracker summary: roles applied to, dates, replies

Abbass checks: portfolio story, resume bullets,
interview readiness, application targeting.
Target platform roles, not modeling roles.
