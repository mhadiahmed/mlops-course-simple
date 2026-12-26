# Day 9: Random Forest — Many Trees Vote

**Time:** ~6 hours · **You need:** Day 8 (overfitting), Week 1 (pipeline, split, metrics)

## 1. The idea

Today you train a second model type: a **random forest**.
You compare it with logistic regression on the same split, with the same metrics.
Same data, same split, same metrics: only the model changes.
That is a fair comparison.

### What is a decision tree?

A **decision tree** is a model that asks yes/no questions about features.
Each question is about one feature and one number.
Example questions for churn:

```text
Is tenure_months < 12?
  Yes: Is support_tickets >= 3?
         Yes: predict churn (1)
         No:  predict no churn (0)
  No:  predict no churn (0)
```

The model follows the answers down to a final answer.
The final answer place is called a **leaf**.
Training a tree means the computer chooses good questions from the training data.
You do not write the questions yourself.

One tree has a problem.
It can memorize the training data with very specific questions.
That is overfitting, from Day 8.
One tree is often unstable.
**Unstable** means small changes in data give a very different tree.

### What is a random forest?

A **random forest** is many decision trees working together.
Each tree sees a slightly different random sample of the training rows.
Each tree also sees a random choice of features at each question.
So the trees are different from each other.

For a new customer, every tree votes: churn or no churn.
**Vote** means each tree gives one answer, and the majority answer wins.
**Majority** means more than half.
The churn probability is about the share of trees that voted churn.
If 45 of 50 trees vote churn, the probability is about 0.90.

DevOps analogy: one tree is one server with one opinion.
A forest is a cluster.
One server can be wrong or down.
The cluster answer is more stable because many servers vote.

### Two settings you will use

A **setting** here means a value you choose before training.
The technical name is **hyperparameter**.
You do not need the technical name today. "Setting" is enough.

- `n_estimators`: the number of trees.
  More trees: slower training, more stable votes.
  You will use 300 trees. On your MacBook Air M1 this is still fast.
- `max_depth`: the maximum number of questions from top to leaf.
  **Depth** means how many questions deep the tree can go.
  No limit (`None`) means trees can memorize.
  A small limit, like 6, makes simpler trees.
  Simpler trees memorize less, but they can also learn too little.

- `random_state=42`: the seed, as in Week 1.
  The forest uses randomness, so the seed makes the result repeatable.
- `n_jobs=-1`: use all CPU cores for training.
  This makes training faster. It does not change the result.

### Does a forest need scaling?

Trees ask questions like "is tenure < 12?".
Scaling changes the numbers, but the order stays the same.
So trees do not need scaling.
Today you keep the same preprocessing pipeline anyway.
Reason: you want to change only the model.
If you change preprocessing and model at the same time,
you cannot say which change caused the new score.

## 2. Worked example

Save this code as `project/exercises/day09_worked_example.py`.
Run it from the `project/` folder:

```bash
python exercises/day09_worked_example.py
```

```python
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

X = pd.DataFrame({
    "tenure_months": [2, 3, 5, 8, 40, 50, 60, 55, 4, 45,
                      6, 70, 10, 35, 7, 48, 3, 58, 12, 30],
    "support_tickets": [5, 4, 6, 3, 0, 1, 0, 0, 5, 1,
                        4, 0, 2, 1, 3, 2, 1, 0, 4, 2],
})
y = pd.Series([1, 1, 1, 1, 0, 0, 0, 0, 1, 0,
               1, 0, 0, 0, 1, 1, 0, 0, 1, 0])

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y)

new_customer = pd.DataFrame({"tenure_months": [3], "support_tickets": [5]})
print("Prediction:", model.predict(new_customer))
print("Churn probability:", round(model.predict_proba(new_customer)[0][1], 3))

unsure_customer = pd.DataFrame({"tenure_months": [20], "support_tickets": [2]})
print("Prediction:", model.predict(unsure_customer))
print("Churn probability:", round(model.predict_proba(unsure_customer)[0][1], 3))
```

Exact output:

```text
Prediction: [1]
Churn probability: 0.9
Prediction: [0]
Churn probability: 0.2
```

Line by line:

- `X` has 20 customers and 2 features.
- `y` is the label for the same 20 customers.
  Short tenure and many tickets usually mean churn (1) in this small data.
  The data is not perfect: some short-tenure customers stay.
- `RandomForestClassifier(n_estimators=50, random_state=42)` makes a forest of 50 trees.
- `model.fit(X, y)` trains all 50 trees.
- The new customer has tenure 3 and 5 tickets.
  The forest predicts churn: `[1]`.
  The probability is 0.9, so about 45 of 50 trees voted churn.
- The unsure customer has tenure 20 and 2 tickets.
  The forest predicts no churn: `[0]`.
  The probability is 0.2, so about 10 of 50 trees voted churn.
  The trees disagree more here. The customer is in the middle.

Notice: you wrote no questions and no rules.
The trees learned the questions from the 20 examples.

## 3. Your turn

Work from the `project/` folder.
Create `project/exercises/day09_random_forest.py`.
Start with this skeleton.
You write the `TODO` parts, one step at a time.
Run the file after each step.

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["tenure_months", "monthly_charges", "support_tickets",
           "late_payments", "usage_hours"]
CATEGORICAL = ["contract_type"]

df = pd.read_csv("data/churn.csv")
X = df[NUMERIC + CATEGORICAL]
y = df["churned"]
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.4, random_state=42, stratify=y)
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp)


def make_pipeline(model):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([("preprocess", preprocess), ("model", model)])


def report(name, model, X_part, y_part):
    predictions = model.predict(X_part)
    probabilities = model.predict_proba(X_part)[:, 1]
    print(
        f"{name}: accuracy={accuracy_score(y_part, predictions):.3f} "
        f"precision={precision_score(y_part, predictions, zero_division=0):.3f} "
        f"recall={recall_score(y_part, predictions):.3f} "
        f"f1={f1_score(y_part, predictions):.3f} "
        f"roc_auc={roc_auc_score(y_part, probabilities):.3f}"
    )
    print(f"{name} confusion matrix: {confusion_matrix(y_part, predictions).tolist()}")


# Step 1 TODO: train logistic regression, report validation.
# Step 2 TODO: train a random forest with 300 trees, no depth limit.
#              Report train and validation.
# Step 3 TODO: train a random forest with 300 trees and max_depth=6.
#              Report train and validation.
```

### Step 1: Logistic regression again

Train `LogisticRegression(max_iter=1000)` in the pipeline.
Report validation scores.
This is your Week 1 result. It must match: accuracy 0.793, ROC-AUC 0.773.
Run:

```bash
python exercises/day09_random_forest.py
```

### Step 2: Random forest, no depth limit

Train this model in the same pipeline:

```python
RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)
```

Report training scores and validation scores.
Run the file again.
Look at the gap between training and validation.
This is the overfitting example from Day 8, with real numbers.

### Step 3: Random forest with max_depth=6

Train the same forest, but add `max_depth=6`.
Report training and validation scores.
Run the file again.
The trees are simpler now.
What happens to the gap?
What happens to recall?

### Step 4: Write your notes

Create `project/notes/day09.md`.
Answer in short sentences:

1. What is a decision tree?
2. How does a random forest make a prediction?
3. Which model is best on validation ROC-AUC today?
4. The unlimited forest has training accuracy 1.000. Why is that not good news?
5. What did `max_depth=6` change? Name one good change and one bad change.
6. Which model would you choose for the churn platform today? Why?

Do not use the test set today.
Validation is for choosing between models.
Test is for one final check, later.

## 4. Check yourself

Your final run must print exactly these lines:

```text
Logistic validation: accuracy=0.793 precision=0.664 recall=0.348 f1=0.457 roc_auc=0.773
Logistic validation confusion matrix: [[706, 44], [163, 87]]
Random forest train: accuracy=1.000 precision=1.000 recall=1.000 f1=1.000 roc_auc=1.000
Random forest train confusion matrix: [[2251, 0], [0, 749]]
Random forest validation: accuracy=0.766 precision=0.553 recall=0.332 f1=0.415 roc_auc=0.734
Random forest validation confusion matrix: [[683, 67], [167, 83]]
Random forest max_depth=6 train: accuracy=0.794 precision=0.861 recall=0.207 f1=0.334 roc_auc=0.842
Random forest max_depth=6 train confusion matrix: [[2226, 25], [594, 155]]
Random forest max_depth=6 validation: accuracy=0.774 precision=0.694 recall=0.172 f1=0.276 roc_auc=0.756
Random forest max_depth=6 validation confusion matrix: [[731, 19], [207, 43]]
```

Read the numbers:

- Unlimited forest: training accuracy 1.000, validation accuracy 0.766.
  Big gap. The trees memorized the training customers.
  This is overfitting.
- Unlimited forest validation ROC-AUC is 0.734.
  Logistic regression is 0.773. Logistic regression is better here.
  A more complex model is not always a better model.
- With `max_depth=6`: training accuracy falls to 0.794.
  The gap is small now. Less memorization.
  Validation ROC-AUC rises to 0.756, but recall falls to 0.172.
  The model finds fewer churners. There is a trade-off.
  **Trade-off** means you gain one thing and lose another.
- Decision for today: logistic regression stays the best model.
  You will need this decision on Day 13.

If your last digit is different, first check the seed and the settings.
Library versions can also change small digits.
You will learn about versions on Day 12.

Also run the week checks from the `project/` folder:

```bash
python checks/run_checks.py --week 2
```

## 5. Hint

<details>
<summary>Hint for the three steps (open only if you are stuck)</summary>

Each step has the same shape:

```python
logistic = make_pipeline(LogisticRegression(max_iter=1000))
logistic.fit(X_train, y_train)
report("Logistic validation", logistic, X_val, y_val)
```

For Step 2, replace the model inside `make_pipeline(...)` with the forest,
and call `report(...)` two times: once with `X_train, y_train`,
once with `X_val, y_val`.
Use the exact names from section 4, for example `"Random forest train"`.
For Step 3, copy Step 2 and add `max_depth=6`.

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 9).

## 6. Say it simply

"A random forest is many decision trees that each vote on the answer, and I compare it with logistic regression on the same split and metrics; on this data logistic regression wins on validation ROC-AUC, 0.773 against 0.734."

## Done when

- [ ] `exercises/day09_worked_example.py` prints probabilities 0.9 and 0.2.
- [ ] `exercises/day09_random_forest.py` prints the exact lines in section 4.
- [ ] You can explain the training/validation gap of the unlimited forest.
- [ ] You can say why logistic regression is still the chosen model.
- [ ] `notes/day09.md` answers the six questions.
- [ ] You ran `python checks/run_checks.py --week 2`.
