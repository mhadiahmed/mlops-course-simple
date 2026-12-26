# Day 8: Data Leakage, Overfitting, and Underfitting

**Time:** ~6 hours · **You need:** Week 1 (features and label, the 60/20/20 split, dummy baseline, logistic regression pipeline, precision/recall/ROC-AUC)

## 1. The idea

Today you learn three ways a model result can lie to you.
The words are: **data leakage**, **overfitting**, and **underfitting**.

### Data leakage

**Data leakage** means the model sees information during training that it will not have when it makes a real prediction.
The information "leaks" from the answer, or from the future, into the features.
The validation score looks very good.
The real score later is bad.

Three common examples:

1. **The identifier.** `customer_id` names one customer.
   It is not a real pattern about churn.
   A model can memorize ids in the training data.
   New customers have new ids, so the memorization does not help.
   This is why you removed `customer_id` in Week 1.
2. **Future information.** `account_closed` is 1 only after the customer already left.
   At prediction time, the account is still open.
   You do not know this value yet.
   A feature must exist **before** the event you predict.
3. **Information made from the label.** `cancellation_fee` is paid only when a customer cancels.
   The fee exists because the label is already 1.
   The model learns "fee means churn".
   That rule is true in old data and useless for a new prediction.

DevOps analogy: leakage is like a test that reads the expected answer from a file.
The test is green.
The system is still broken.
A green test with leaked answers gives false confidence.

One more form of leakage: fitting preprocessing on all rows before the split.
Example: you scale all 5,000 rows, then split.
The scaler learned from validation rows too.
Your Week 1 `Pipeline` prevents this.
The pipeline fits the scaler on training rows only.
Keep using a pipeline.

### Overfitting

**Overfitting** means the model memorizes the training data.
**Memorize** means it remembers single examples, not general patterns.
Training score is very high.
Validation score is much lower.
The model learned noise.
**Noise** means random details that do not repeat in new data.

DevOps analogy: overfitting is like tuning a system only for one load test.
It passes that exact test.
It fails with real traffic.

### Underfitting

**Underfitting** means the model is too simple.
It does not learn the real patterns.
Training score is low.
Validation score is also low.
The two scores are close, but both are bad.

Your dummy baseline is underfitting.
It always predicts "no churn".
Accuracy is 75%, but recall is 0%.
It learned nothing about customers.

### The train/validation gap

Compare the training score and the validation score.
This difference is called the **gap**.

| Situation | Training score | Validation score | Meaning |
|---|---|---|---|
| Underfitting | low | low, close to training | model too simple |
| Good fit | good | good, close to training | model learned patterns |
| Overfitting | very high | much lower | model memorized |

Tomorrow you will see a clear overfitting example.
Today you compare the dummy model and logistic regression.
You also create leakage on purpose, one time, to see the danger.

## 2. Worked example

Save this code as `project/exercises/day08_worked_example.py`.
Run it from the `project/` folder:

```bash
python exercises/day08_worked_example.py
```

```python
import pandas as pd

data = pd.DataFrame({
    "customer": ["A", "B", "C", "D", "E", "F"],
    "tenure_months": [2, 40, 5, 60, 3, 50],
    "account_closed": [1, 0, 1, 0, 1, 0],
    "churned": [1, 0, 1, 0, 1, 0],
})

prediction = data["account_closed"]
correct = (prediction == data["churned"]).sum()
print(data)
print("Correct:", correct, "of", len(data))
print("Accuracy:", correct / len(data))
```

Exact output:

```text
  customer  tenure_months  account_closed  churned
0        A              2               1        1
1        B             40               0        0
2        C              5               1        1
3        D             60               0        0
4        E              3               1        1
5        F             50               0        0
Correct: 6 of 6
Accuracy: 1.0
```

Line by line:

- The DataFrame has 6 customers.
- `tenure_months` is a normal feature. You know it before churn.
- `account_closed` is future information. The account closes after churn.
- `churned` is the label.
- `prediction = data["account_closed"]` uses the future column as the prediction.
- `prediction == data["churned"]` compares each prediction with the label.
  It gives `True` or `False` for each row.
- `.sum()` counts the `True` values. Here it counts 6.
- Accuracy is 6 / 6 = 1.0. A perfect score.

The score is perfect and the rule is useless.
For a real customer today, `account_closed` is always 0.
The customer has not left yet.
So this rule predicts "no churn" for everybody.
Perfect score, zero value. That is leakage.

## 3. Your turn

Work from the `project/` folder for all commands today.
Create the file `project/exercises/day08_leakage.py`.
Start with this skeleton.
The helper functions are the same ideas as Week 1.
You write the parts marked `TODO`, one step at a time.
Run the file after each step.

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["tenure_months", "monthly_charges", "support_tickets",
           "late_payments", "usage_hours"]
CATEGORICAL = ["contract_type"]


def split(df, numeric):
    X = df[numeric + CATEGORICAL]
    y = df["churned"]
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.4, random_state=42, stratify=y)
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp)
    return X_train, X_val, y_train, y_val


def make_pipeline(model, numeric):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([("preprocess", preprocess), ("model", model)])


def report(name, model, X, y):
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]
    print(
        f"{name}: accuracy={accuracy_score(y, predictions):.3f} "
        f"precision={precision_score(y, predictions, zero_division=0):.3f} "
        f"recall={recall_score(y, predictions):.3f} "
        f"roc_auc={roc_auc_score(y, probabilities):.3f}"
    )


df = pd.read_csv("data/churn.csv")

# Step 1 TODO: split df with NUMERIC.
# Train a dummy model. Report train and validation.
# Train logistic regression. Report train and validation.

# Step 2 TODO: make a copy of df called leaked.
# Add a new column: cancellation_fee = churned * 50.
# Split with NUMERIC + ["cancellation_fee"].
# Train logistic regression. Report validation only.
```

### Step 1: Compare training and validation scores

Write the Step 1 code yourself.
Use `DummyClassifier(strategy="most_frequent")` for the dummy model.
Use `LogisticRegression(max_iter=1000)` for logistic regression.
Fit each model on `X_train, y_train`.
Call `report(...)` four times:
dummy train, dummy validation, logistic train, logistic validation.
Run:

```bash
python exercises/day08_leakage.py
```

Look at the gap for each model.
Which model is underfitting?
Is logistic regression overfitting? Why, or why not?

### Step 2: Create leakage on purpose

Write the Step 2 code yourself.
`cancellation_fee` is 50 when the customer churned, and 0 when not.
In real life, you learn about the fee only after the customer cancels.
Train the model with this leaked column.
Report the validation scores.
Run the file again.

### Step 3: Write your notes

Create `project/notes/day08.md`.
Answer in your own words, in short sentences:

1. What is data leakage?
2. Why is `customer_id` not a feature?
3. Why is `cancellation_fee` leakage?
4. What is overfitting? What do the training and validation scores look like?
5. What is underfitting? Which of your models underfits?
6. Name one feature for churn that would be future information.

## 4. Check yourself

Your final run must print exactly these five lines:

```text
Dummy train: accuracy=0.750 precision=0.000 recall=0.000 roc_auc=0.500
Dummy validation: accuracy=0.750 precision=0.000 recall=0.000 roc_auc=0.500
Logistic train: accuracy=0.782 precision=0.641 recall=0.291 roc_auc=0.776
Logistic validation: accuracy=0.793 precision=0.664 recall=0.348 roc_auc=0.773
Leaked logistic validation: accuracy=1.000 precision=1.000 recall=1.000 roc_auc=1.000
```

Read the numbers:

- Dummy: training and validation scores are equal and recall is 0.
  This is underfitting.
- Logistic: training accuracy 0.782, validation accuracy 0.793.
  The gap is small. This is not overfitting.
- Leaked model: every validation score is 1.000.
  A perfect score is a warning sign, not a success.
  First suspect leakage, then celebrate.

Also run the week checks from the `project/` folder:

```bash
python checks/run_checks.py --week 2
```

## 5. Hint

<details>
<summary>Hint for Step 1 and Step 2 (open only if you are stuck)</summary>

Step 1 pattern, for one model:

```python
X_train, X_val, y_train, y_val = split(df, NUMERIC)
dummy = make_pipeline(DummyClassifier(strategy="most_frequent"), NUMERIC)
dummy.fit(X_train, y_train)
report("Dummy train", dummy, X_train, y_train)
report("Dummy validation", dummy, X_val, y_val)
```

Repeat the same four lines for logistic regression.
For Step 2, first copy the data: `leaked = df.copy()`.
Then add the column, split `leaked`, and pass
`NUMERIC + ["cancellation_fee"]` to both `split(...)` and `make_pipeline(...)`.

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 8).

## 6. Say it simply

"Data leakage means the model uses information it will not have at prediction time, so validation looks perfect but the real model fails; overfitting memorizes training data, and underfitting is too simple to learn the pattern."

## Done when

- [ ] `exercises/day08_worked_example.py` runs and prints accuracy 1.0.
- [ ] `exercises/day08_leakage.py` prints the five exact lines in section 4.
- [ ] You can explain why the leaked score of 1.000 is a warning sign.
- [ ] You can say which model underfits, using the numbers.
- [ ] `notes/day08.md` answers the six questions in your own words.
- [ ] You ran `python checks/run_checks.py --week 2`.
