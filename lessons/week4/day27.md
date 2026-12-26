# Day 27 — Retraining Guardrails: Never Promote a Worse Model

**Time:** ~6 hours · **You need:** Day 25 (pipeline), Day 26 (drift + PSI), Week 2 (MLflow registry), Week 3 (deployment).

## 1. The idea

Yesterday you learned to detect drift. Today: what happens next?

The simple answer is "retrain the model on new data." But automatic retraining is dangerous. New data can be broken. A bug can make training worse. If the system automatically replaces the production model with a worse model, you have automated a failure.

A **guardrail** is a rule that stops a dangerous action automatically. Today you build guardrails around retraining.

New words, defined simply:

- **Retraining:** training a new model version on newer data.
- **Trigger:** the event that starts retraining. Common triggers: a schedule (every Monday), a drift alert (PSI above threshold), or enough new labeled data. **Labeled data** is data where you know the true answer, for example customers who really churned.
- **Promote:** move a model version to production, so real traffic uses it.
- **Champion / challenger:** the champion is the current production model. The challenger is the new model that wants to replace it. The challenger must prove it is better.
- **Shadow deployment:** the challenger receives a copy of real requests and makes predictions, but users still see the champion's answers. You compare the two safely. No user risk.
- **Canary deployment:** the challenger gets a small part of real traffic first, for example 5%. If metrics stay healthy, you increase the share step by step. If something breaks, only 5% of users were affected.
- **Rollback:** return production to the previous model version. Rollback must be fast and boring: one command or one registry change, tested before you need it.

DevOps analogy: this is exactly how you deploy software safely. New version, small traffic first, watch metrics, roll back fast if needed. ML adds one extra rule: the new model must also beat the old model on quality metrics, not only "run without crashing."

The core rules for today:

1. A trigger starts retraining. A trigger never promotes by itself.
2. The challenger is compared with the champion on the same test data.
3. If the challenger is not better by a clear margin, it is not promoted. The champion stays.
4. Promotion is gradual when possible: shadow, then canary, then full.
5. Rollback is prepared and practiced before promotion.

A **margin** means: "better by at least this much." Example: promote only if accuracy improves by at least 0.01. A tiny improvement of 0.0001 may be luck, not real quality.

## 2. Worked example

Tiny example with invented numbers. This is not your churn model.

Champion accuracy: 0.80. Margin: 0.01. So a challenger needs accuracy above 0.81 to be promoted.

```python
def should_promote(champion_acc, challenger_acc, margin=0.01):
    return challenger_acc > champion_acc + margin

print(should_promote(0.80, 0.79))   # worse
print(should_promote(0.80, 0.805))  # a little better, inside margin
print(should_promote(0.80, 0.83))   # clearly better
```

Line by line:

- The function takes both accuracies and a margin.
- It returns `True` only if the challenger beats the champion **plus** the margin.

Expected output:

```text
False
False
True
```

Read the middle case carefully. 0.805 is better than 0.80, but not by enough. The guardrail says no. This protects you from promoting noise. **Noise** means random small changes that do not mean real improvement.

A trigger check with yesterday's PSI:

```python
def retrain_needed(psi_value, threshold=0.25):
    return psi_value >= threshold

print(retrain_needed(0.0575))
print(retrain_needed(0.6238))
```

Expected output:

```text
False
True
```

Note the separation: drift triggers **retraining**. The champion/challenger comparison controls **promotion**. Two different decisions, two different guardrails.

## 3. Your turn

**Step 1.** In `project/src/churn_platform/pipeline.py`, review your Day 25 `evaluate_model`. Make sure it follows today's rule: compare challenger vs. champion on the same test data, require a margin, and return `False` when the champion does not exist yet only if you decide that is safe — write your decision in a comment. (Common choice: the first model can be promoted after manual review, because there is no champion to beat.)

Run after this step: `PYTHONPATH=src python -m churn_platform.pipeline` and confirm the behavior did not break.

**Step 2.** Add a drift trigger to the pipeline. Before training, compute PSI for `monthly_charges` (and `tenure` if you have it) between reference data and the newest data, using `src/churn_platform/drift.py`. Print the PSI and level. If the level is `"alert"`, print `"drift alert: retraining recommended"` and continue training. If `"stable"`, still allow a scheduled run, but print that drift is stable. The point: the pipeline reports why it is running.

Run after this step: `PYTHONPATH=src python -m churn_platform.pipeline` and read the drift lines in the output.

**Step 3.** Write the promotion decision to a log. Each pipeline run appends one line to `project/logs/promotions.log`: date, champion accuracy, challenger accuracy, decision (`promoted` or `kept champion`), and the reason. Create the `logs/` folder if needed. This log is your audit trail. An **audit trail** is a record that lets you answer later: "what changed, when, and why?"

Run after this step: run the pipeline twice and read the log. It must have two lines.

**Step 4.** Rollback drill. A **drill** is practice for an emergency, done when there is no emergency.

1. Note the current production model version in the MLflow registry.
2. Promote a different version (or re-register the same model as a new version and promote it).
3. Roll back: set production to the version from step 1.
4. Restart or reload the API if your Week 3 setup needs it, and call `/health` and one prediction endpoint.
5. Time how long the rollback took. Write the steps and the time in `project/notes/day27.md`.

**Step 5.** In `notes/day27.md`, also write your deployment plan in simple words: shadow first (what you compare), then canary (what percentage, what you watch), then full promotion, and the exact rollback step. If your current setup cannot do shadow or canary yet, say so honestly and describe how you would add it. Honest limits are better than invented features, in notes and in interviews.

## 4. Check yourself

- The pipeline prints drift PSI and level before training.
- A challenger inside the margin is not promoted. Test this by temporarily setting a very large margin, running the pipeline, and confirming "kept champion." Then restore the margin.
- `logs/promotions.log` has one line per run, with a reason.
- You completed a rollback drill and wrote down the steps and time.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: challenger always wins or always loses</summary>

Check that champion and challenger are evaluated on the **same** test data with the **same** metric code. Different test sets make the comparison meaningless. Also check the margin sign: challenger must be greater than champion **plus** margin.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"Drift or a schedule triggers retraining, but a new model is promoted only if it beats the production model by a clear margin, and I can roll back in one tested step."

## Done when

- [ ] I can define trigger, promote, champion/challenger, shadow, canary, and rollback.
- [ ] The pipeline checks drift and explains why it is running.
- [ ] Promotion requires beating the champion by a margin.
- [ ] Every promotion decision is logged with a reason.
- [ ] I practiced rollback and timed it.
