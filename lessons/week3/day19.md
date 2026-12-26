# Day 19 — Batch vs Real-Time Inference

**Time:** ~6 hours · **You need:** Day 15 (real-time API), Week 1–2 (pandas, pipeline, leakage). Data: `data/churn.csv`, 5,000 rows.

## 1. The idea

**Inference** means using a trained model to make predictions on new data.
Training is learning. Inference is using what was learned.
There are two main ways to do inference.

New words first.

- **Real-time inference**: one request, one answer, right now. Your Day 15 API does this. A user waits for the answer. Speed matters.
- **Batch inference**: many rows at one time, answers saved to a file or table. Nobody waits. Example: score all 5,000 customers every night. In the morning, the marketing team uses the scores.
- **Batch job**: a program that runs, processes a lot of data, and exits. It is not a server. It does not wait for requests.
- **Latency**: how long one request takes, from send to answer. Measured in milliseconds (ms). 1,000 ms = 1 second.
- **Throughput**: how many rows or requests you process per second. Batch jobs care about throughput. APIs care about latency.
- **Score**: to run the model on data and get probabilities. "Score the customers" means "predict churn probability for each customer".

DevOps analogy: real-time is like a web server answering requests.
Batch is like a cron job that runs a report every night.
You already know both patterns. Only the payload is new: a model.

When is each one right?

| Question | Real-time API | Batch job |
|---|---|---|
| Who needs the answer? | A user or program, now | A team or system, later |
| Example | "Will this customer churn?" during a support call | Nightly churn scores for all customers |
| Speed need | Low latency, under ~1 second | Finish before morning |
| Cost shape | Server runs all day, even with no requests | Runs for minutes, then stops. You pay only for run time |
| Failure effect | User sees an error now | Job can retry. Nobody is waiting |
| Data | One customer per request | Thousands or millions of rows |

The trade-off in one line:
real-time buys speed with an always-running server.
Batch buys low cost with waiting.

For churn, batch is often the right main choice.
Churn action is usually a campaign: emails, offers, calls.
Campaigns are planned daily or weekly. They do not need a 100 ms answer.
The API is still useful: a support agent may want one customer's risk during a call.
Many real systems run both. Same model, two doors.

Important: both doors must use the same model and the same feature logic.
If batch and API prepare features differently, they give different answers for the same customer.
That bug is called **training-serving skew** when serving differs from training.
Your defense: one pipeline object, used by both. You already do this.

RAM note: 5,000 rows is tiny. Batch scoring today is light.
Do not start Colima today. You do not need Docker for a batch job.

## 2. Worked example

This tiny example uses toy numbers. It shows the cost shape, not your real model.
Your exercise later will score the real 5,000 customers.

```python
rows = 5000
seconds_per_row = 0.002
print("batch seconds:", rows * seconds_per_row)
print("one request seconds:", seconds_per_row)
```

Exact output:

```text
batch seconds: 10.0
one request seconds: 0.002
```

Read it like this:

- One real-time request takes 0.002 seconds of model time. Very fast. But the server must run all day, waiting.
- The batch job processes 5,000 rows in 10 seconds of model time. Then it exits. For the other 23 hours and 59 minutes, it costs nothing.

Real numbers differ. A logistic regression pipeline scores 5,000 rows much faster than 10 seconds, because pandas and scikit-learn process rows together, not one by one.
The shape of the trade-off is what matters:
batch pays for minutes of compute. Real-time pays for an always-on server.

One more idea before the exercise: **chunking**.
If a file has 100 million rows, you cannot load it all into 8GB RAM.
You read it in pieces, called chunks. Score one chunk. Save. Next chunk.
Today 5,000 rows fit easily, so no chunking in code.
Know the word. You will meet it in job interviews.

## 3. Your turn

Work inside `project/` for all steps.
Run each step. Check the output. Then go to the next step.

### Step 1 — Look at the batch_score stub (~15 minutes)

Open `src/churn_platform/batch_score.py`.
Read the TODO comments.
Your job: read a CSV, load the model once, score all rows, write a scores CSV.

Plan the input and output now, before code:

- Input: `data/churn.csv` (5,000 rows, with `customer_id` and the six features; the training file also has `churned`).
- Output: `outputs/scores.csv` with three columns: `customer_id`, `churn_probability`, `churn_prediction`.

Why keep `customer_id` in the output? So the team knows which score belongs to which customer.
Why is `customer_id` not a model feature? It is an ID. It carries no pattern. Week 2 covered this.

### Step 2 — Write the scoring function (~60 minutes)

Write this in `src/churn_platform/batch_score.py`:

```python
"""Batch scoring: score many customers at once, save to CSV."""

import argparse
import os

import joblib
import pandas as pd

FEATURES = [
    "tenure_months",
    "monthly_charges",
    "support_tickets",
    "late_payments",
    "usage_hours",
    "contract_type",
]
THRESHOLD = 0.5


def score_frame(model, df: pd.DataFrame) -> pd.DataFrame:
    probabilities = model.predict_proba(df[FEATURES])[:, 1]
    return pd.DataFrame(
        {
            "customer_id": df["customer_id"],
            "churn_probability": probabilities.round(4),
            "churn_prediction": (probabilities >= THRESHOLD).astype(int),
        }
    )
```

Line by line:

- `FEATURES` lists the six feature columns, in a fixed order. The model sees exactly these columns. `customer_id` and `churned` are excluded on purpose. Excluding `churned` prevents leakage: the answer is never a feature.
- `df[FEATURES]` selects only those columns from the table.
- `model.predict_proba(...)[:, 1]` scores all rows at once. `[:, 1]` means: all rows, class-1 column. This is the batch difference: one call for 5,000 rows, not 5,000 calls.
- The result table has the ID, the probability, and the 0/1 prediction using the same threshold as the API. Same model, same threshold, same answers. That consistency is the point.

If you chose a different threshold in Week 2, use it here and in `api.py`. They must match.

### Step 3 — Add the command-line entry point (~45 minutes)

Add this below `score_frame`:

```python
def main() -> None:
    parser = argparse.ArgumentParser(description="Score customers in batch")
    parser.add_argument("--input", default="data/churn.csv")
    parser.add_argument("--output", default="outputs/scores.csv")
    parser.add_argument(
        "--model",
        default=os.getenv("MODEL_PATH", "models/model.joblib"),
    )
    args = parser.parse_args()

    model = joblib.load(args.model)
    df = pd.read_csv(args.input)
    scores = score_frame(model, df)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    scores.to_csv(args.output, index=False)
    print(f"Scored {len(scores)} rows -> {args.output}")


if __name__ == "__main__":
    main()
```

New words:

- **argparse**: Python's built-in library for command-line arguments. `--input` and `--output` are options you can set when you run the program. Defaults mean: you can also run it with no options.
- The model loads one time, before scoring. Same rule as the API.
- `os.makedirs(..., exist_ok=True)` creates the `outputs/` folder if it does not exist.
- `index=False` means: do not write pandas row numbers into the CSV.

### Step 4 — Run it (~30 minutes)

From `project/`:

```bash
PYTHONPATH=src python -m churn_platform.batch_score
```

Expected output shape:

```text
Scored 5000 rows -> outputs/scores.csv
```

Check the output file:

```bash
head outputs/scores.csv
wc -l outputs/scores.csv
```

Expected shape: a header `customer_id,churn_probability,churn_prediction`, then data rows.
`wc -l` should print `5001`: 5,000 data rows plus 1 header line.

### Step 5 — Sanity-check the scores (~45 minutes)

A **sanity check** is a quick check that results are reasonable.
Run this small script from `project/`:

```bash
python - <<'EOF'
import pandas as pd

scores = pd.read_csv("outputs/scores.csv")
print(scores["churn_probability"].describe())
print(scores["churn_prediction"].value_counts())
EOF
```

Check with your eyes:

- All probabilities are between 0 and 1.
- The mean probability is in a sensible range. In the training data, 1,248 of 5,000 customers churned, about 25%. A mean predicted probability near that range is sensible. Far from it means a bug.
- Both prediction classes appear. All zeros or all ones would be suspicious.

Your exact numbers will differ. The shapes above are what to verify.

### Step 6 — Compare the two doors (~45 minutes)

Pick the first customer from `data/churn.csv`.
You scored them in batch. Now score the same customer through the API logic.
You do not need Docker. Run the API locally like Day 15, send the same values with `curl`, compare the probability with the first row of `outputs/scores.csv`.
They should match (small rounding differences are OK).

This proves: same model, same features, same answer, two doors.

Stop the API server with `Ctrl+C` when done.

### Step 7 — Decide, in writing (~30 minutes)

Write `notes/day19.md` with a decision table for three cases.
For each case write: batch or real-time, and why, in one sentence.

1. Nightly list of customers for a retention campaign.
2. Support agent screen showing churn risk during a call.
3. Monthly report for management.

Also write: what would make you change each decision?
Example: "If the campaign must react within minutes, move to real-time."

## 4. Check yourself

- `PYTHONPATH=src python -m churn_platform.batch_score` prints `Scored 5000 rows`.
- `outputs/scores.csv` has 5,001 lines and three columns.
- All probabilities are between 0 and 1. Mean is near the training churn rate (~25%).
- The same customer gets the same probability from batch and from the API.
- You can say when batch is right and when real-time is right, with cost and latency reasons.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

The Day 15–19 checks should pass.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If you get `KeyError: 'customer_id'`, your input CSV does not have that column, or you passed the wrong `--input` file. Check with `head data/churn.csv`.

If `predict_proba` complains about feature names, your `FEATURES` list does not match training. Compare with the header of `data/churn.csv`. The six features are: `tenure_months`, `monthly_charges`, `support_tickets`, `late_payments`, `usage_hours`, `contract_type`.

If batch and API probabilities differ for the same customer, check the threshold is not the cause (threshold changes the 0/1, not the probability). Then check both use the same model file and the same feature values. A typed value error in `curl` is the most common cause.

If the output folder error appears, you are probably not in `project/`. All paths in this lesson are relative to `project/`.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"Batch inference scores many customers at once on a schedule at low cost, while real-time inference answers one request immediately through an always-on API; I choose based on latency need and cost."

## Done when

- [ ] `src/churn_platform/batch_score.py` scores a CSV with one `predict_proba` call
- [ ] `outputs/scores.csv` has 5,000 scored rows plus header
- [ ] Probabilities pass the sanity check (0–1, sensible mean)
- [ ] Batch and API give the same probability for the same customer
- [ ] `notes/day19.md` has the three decisions with reasons
- [ ] No server or container left running
