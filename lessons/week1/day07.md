# Day 7 — Metrics properly: confusion matrix, precision, recall, F1, ROC-AUC, thresholds

**Time:** ~6 hours · **You need:** Day 6 (full pipeline model), Day 4 (accuracy trap, recall in plain words), Day 5 (probability and the 0.5 rule).

How to spend the time: read section 1 in two sittings (1.5 hours), type and run the worked example (1 hour), do your turn (1.5 hours), week review below (1.5 hours), prepare your Day 7 checkpoint (30 min).

## 1. The idea

Day 4 taught us accuracy can lie. Today we learn metrics that tell the truth. We judge the Day 6 pipeline on the validation set: 1,000 customers, 750 stayed, 250 churned.

### The confusion matrix: four kinds of outcome

Every prediction is one of four kinds:

- **True positive (TP)** — model said churn (1), customer really churned. Correct alarm.
- **False positive (FP)** — model said churn (1), customer stayed. False alarm.
- **False negative (FN)** — model said stay (0), customer really churned. Missed churner.
- **True negative (TN)** — model said stay (0), customer stayed. Correct calm.

"Positive" means the model predicted 1. "True/false" means the prediction was right or wrong. A **confusion matrix** is a 2x2 table of these four counts. `confusion_matrix(y_val, predictions)` returns it in this layout:

```text
[[TN  FP]
 [FN  TP]]
```

Rows are the true label (first row: really stayed; second row: really churned). Columns are the prediction (first column: predicted stay; second column: predicted churn).

### Precision: when we flag, how often are we right?

**Precision** answers: of all customers we flagged as churners, what fraction really churned?

```text
precision = TP / (TP + FP)
```

High precision means few false alarms. The retention team does not waste time and discount offers on customers who were never leaving.

### Recall: of all real churners, how many did we catch?

**Recall** answers: of all customers who really churned, what fraction did we flag?

```text
recall = TP / (TP + FN)
```

This is the Day 4 plain-words idea, now with a formula. High recall means few missed churners.

Precision and recall pull in opposite directions. Flag everyone: recall is perfect (catch all churners), precision is terrible (most flags are false alarms). Flag only the most obvious case: precision is high, recall is terrible. This tension is called the **precision/recall trade-off**. There is no free lunch. The business must choose what matters more.

### F1: one number balancing precision and recall

**F1 score** combines precision and recall into one number:

```text
F1 = 2 * precision * recall / (precision + recall)
```

You do not need to compute this by hand. Know what it is for: comparing models when you care about both precision and recall. F1 is low if either precision or recall is low. It punishes one-sided models. The dummy from Day 4, with recall 0, has F1 of 0.

### Probabilities and threshold

Day 5: the model computes a churn **probability** per customer, and `predict` uses the rule "probability at least 0.5 → predict 1". The 0.5 cut-off is called the **threshold**.

`predict_proba` gives us the probabilities directly, so we can choose our own threshold:

- Lower threshold (for example 0.3): flag more customers. Recall goes up. Precision goes down.
- Higher threshold (for example 0.7): flag fewer customers. Precision goes up. Recall goes down.

The threshold is a **business decision**, not only a technical one. If a retention offer is cheap and losing a customer is expensive, flag more people. If offers are expensive, flag fewer.

`predict_proba(X_val)` returns two probability columns per customer: probability of class 0 and probability of class 1. We want class 1 (churn). The code `[:, 1]` means "all rows, column number 1". Column numbering starts at 0, so column 1 is the second column: probability of churn.

To apply a threshold: `(probabilities >= threshold)` gives `True`/`False` per customer. `.astype(int)` converts `True` to 1 and `False` to 0, so metrics can use it.

### ROC-AUC: ranking quality, in plain words

**ROC-AUC** answers a different question: if we pick one random churner and one random stayer, how often does the model give the churner a higher probability?

- 0.5 means useless ranking, like flipping a coin.
- 1.0 means perfect ranking: every churner gets a higher probability than every stayer.
- Our model will score about 0.77.

ROC-AUC does not depend on one threshold. It measures the quality of the probabilities themselves, across all thresholds. That makes it useful for comparing models before choosing a threshold.

## 2. Worked example

Create `exercises/day07_worked.py`. First block: Day 3 split. Second block: Day 6 pipeline. New code at the end.

```python
import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/churn.csv")
feature_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours", "contract_type"]
X = df[feature_columns]
y = df["churned"]
X_train, X_rest, y_train, y_rest = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42)

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

numeric_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours"]
prep = ColumnTransformer([
    ("num", StandardScaler(), numeric_columns),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["contract_type"]),
])
model = Pipeline([
    ("prep", prep),
    ("model", LogisticRegression(max_iter=1000)),
])
model.fit(X_train, y_train)

from sklearn.metrics import (confusion_matrix, precision_score,
                             recall_score, f1_score, roc_auc_score)

predictions = model.predict(X_val)
probabilities = model.predict_proba(X_val)[:, 1]
print(confusion_matrix(y_val, predictions))
print(precision_score(y_val, predictions))
print(recall_score(y_val, predictions))
print(f1_score(y_val, predictions))
print(roc_auc_score(y_val, probabilities))
print(probabilities[:5])
for threshold in [0.5, 0.4, 0.3, 0.2]:
    flagged = (probabilities >= threshold).astype(int)
    print(threshold, sum(flagged),
          round(precision_score(y_val, flagged), 3),
          round(recall_score(y_val, flagged), 3))
```

Run it from inside `project/`:

```bash
python exercises/day07_worked.py
```

Exact output:

```text
[[706  44]
 [163  87]]
0.6641221374045801
0.348
0.4566929133858268
0.7732746666666667
[0.25198012 0.38211241 0.03319574 0.1771627  0.2209604 ]
0.5 131 0.664 0.348
0.4 228 0.535 0.488
0.3 370 0.449 0.664
0.2 531 0.384 0.816
```

Line by line (new lines only):

- `predictions = model.predict(X_val)` — 0/1 predictions using the default 0.5 threshold, as before.
- `probabilities = model.predict_proba(X_val)[:, 1]` — churn probability for each validation customer. `[:, 1]` selects all rows, second column.
- `confusion_matrix(y_val, predictions)` — output `[[706, 44], [163, 87]]`. Read it: TN = 706 (said stay, stayed), FP = 44 (said churn, stayed), FN = 163 (said stay, churned), TP = 87 (said churn, churned). Check: 706 + 44 = 750 stayers. 163 + 87 = 250 churners. 87 + 44 = 131 flagged, matching Day 6.
- `precision_score(...)` — `0.6641...`, so 66.4%. Check by hand: TP / (TP + FP) = 87 / 131 = 0.664. When we flag a customer, we are right about 2 times out of 3.
- `recall_score(...)` — `0.348`, so 34.8%. Check: TP / (TP + FN) = 87 / 250 = 0.348. We catch about 1 in 3 churners at threshold 0.5. Compare with the dummy: 0 of 250.
- `f1_score(...)` — `0.4567...`, about 0.457. One balanced number.
- `roc_auc_score(y_val, probabilities)` — `0.7733...`, about 0.773. Note: this metric takes **probabilities**, not 0/1 predictions. It measures ranking quality.
- `probabilities[:5]` — first 5 churn probabilities: about 0.252, 0.382, 0.033, 0.177, 0.221. All below 0.5, so all 5 are predicted "stay" by default.
- The `for` loop tries 4 thresholds. `round(x, 3)` rounds to 3 decimal places for readable output. Each line prints: threshold, number flagged, precision, recall.

The threshold table:

| Threshold | Flagged | Precision | Recall |
|---|---|---|---|
| 0.5 | 131 | 0.664 | 0.348 |
| 0.4 | 228 | 0.535 | 0.488 |
| 0.3 | 370 | 0.449 | 0.664 |
| 0.2 | 531 | 0.384 | 0.816 |

Read the trade-off. At threshold 0.2 we catch 81.6% of churners, but we flag 531 customers and only 38.4% of flags are real churners. At 0.5 we flag only 131, precision is 66.4%, but we miss most churners. Neither is "correct". It depends on the cost of a false alarm vs the cost of a missed churner.

Full picture of our model at threshold 0.5: accuracy 79.3%, precision 66.4%, recall 34.8%, F1 0.457, ROC-AUC 0.773. That is an honest report. "79.3% accurate" alone would hide the low recall.

## 3. Your turn

Create `exercises/day07.py`. Write the code yourself. Run the file after each step.

1. Write the Day 3 split code and the Day 6 pipeline code. Fit the model.
2. Get `probabilities` with `predict_proba(X_val)[:, 1]`.
3. For thresholds 0.35 and 0.25, print: threshold, number flagged, precision, recall, and F1, each rounded to 3 decimals. Use a `for` loop like the worked example.
4. Create `notes/day07-metrics.md`. Write: the confusion matrix in words (TN, FP, FN, TP with numbers); precision, recall, F1, ROC-AUC with numbers; then your recommendation: the business says a retention offer is cheap, and losing a customer is expensive. Which threshold from 0.5 / 0.4 / 0.3 / 0.2 do you recommend, and why? There is no single right answer. Your reasoning is what matters.

## 4. Check yourself

Your output must contain:

```text
0.35 297 0.495 0.588 0.537
0.25 439 0.415 0.728 0.528
```

That is: at threshold 0.35, flag 297 customers, precision 0.495, recall 0.588, F1 0.537. At threshold 0.25, flag 439, precision 0.415, recall 0.728, F1 0.528.

Your notes must include the confusion counts 706 / 44 / 163 / 87 and a threshold recommendation with a reason based on costs.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Your loop is the worked example loop with `[0.35, 0.25]` and one more value in the print: `round(f1_score(y_val, flagged), 3)`. Import `f1_score` too.

</details>

Still stuck? Read the solution for Day 7 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"At threshold 0.5 our model has 79.3% accuracy, 66.4% precision, and 34.8% recall with ROC-AUC 0.773, and lowering the threshold trades precision for recall — the right threshold is a business cost decision."

## Week 1 review

Before the checkpoint, review the whole week. Do this without looking at the lessons first. Then check.

1. Primer: load a CSV, take one column, filter rows, check missing values, groupby. Why is the mean of a 0/1 column a rate?
2. Day 1: what did exploration find? Name 3 findings with numbers.
3. Day 2: feature, label, identifier, leakage. Why is `customer_id` excluded?
4. Day 3: why split into train/validation/test? What do `stratify` and `random_state` do?
5. Day 4: the dummy baseline. Why is 75% accuracy misleading?
6. Day 5: logistic regression in plain words: weight, score, probability, 0.5 rule.
7. Day 6: scaling, one-hot encoding, Pipeline, training/serving skew.
8. Day 7: confusion matrix, precision, recall, F1, ROC-AUC, threshold trade-off.

Write your answers in `notes/week1-review.md`. Short answers, your own words. If you cannot answer one, re-read that lesson. That is the review working as intended.

**Checkpoint:** this is the end of Week 1. Prepare your Day 7 checkpoint as described in `CHECKPOINTS.md` in the course root, and submit it for checking before starting Week 2.

## Done when

- [ ] `exercises/day07.py` runs and prints the two threshold lines in section 4.
- [ ] `notes/day07-metrics.md` explains the confusion matrix and recommends a threshold with a cost-based reason.
- [ ] `notes/week1-review.md` answers all 8 review questions in your own words.
- [ ] You can state the model's full report from memory: accuracy 79.3%, precision 66.4%, recall 34.8%, F1 0.457, ROC-AUC 0.773.
- [ ] Day 7 checkpoint prepared per `CHECKPOINTS.md`.
