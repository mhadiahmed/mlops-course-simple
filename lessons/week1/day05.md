# Day 5 — First real model: logistic regression

**Time:** ~6 hours · **You need:** Day 4 (dummy baseline, `fit`, `predict`, accuracy) and Day 3 (split).

How to spend the time: read section 1 slowly — this is your first real model (1.5 hours), type and run the worked example (1 hour), do your turn (1.5 hours), write notes comparing the model with the dummy (45 min), then review Day 4's accuracy trap with today's numbers (1 hour, with breaks).

## 1. The idea

Today we train a real model: **logistic regression**. Despite the name, it is used for classification (predicting 0 or 1). The name is historical. Do not let it confuse you.

Here is how it works, in plain words.

### Step 1: a weighted score

For each customer, the model multiplies each feature by a **weight** and adds everything up:

```text
score = w1*tenure + w2*charges + w3*tickets + w4*late + w5*usage + b
```

- A **weight** says how much a feature pushes the score up or down. A positive weight means "more of this → higher score". A negative weight means "more of this → lower score".
- `b` is a starting value, added for every customer. It is called the **intercept** or bias term. Think of it as the default score before looking at the customer.

Analogy: a weighted score is like a risk score in a monitoring system. Each signal adds or removes points. Many tickets add points. Long tenure removes points.

Where do the weights come from? The model **learns** them during `fit`. It tries weights, checks its predictions on the training data, and adjusts the weights to make fewer mistakes. It repeats this many times. You do not choose the weights by hand.

From Day 1, you can guess some signs. More support tickets → more churn, so that weight should be positive. Longer tenure → less churn, so that weight should be negative. The model should discover this by itself.

### Step 2: score becomes a probability

A raw score can be any number: -5, 0.3, 12. We want a **probability**: a number between 0 and 1. Probability 0.8 means "80% chance this customer churns". Probability 0.1 means "10% chance".

Logistic regression turns the score into a probability with a smooth S-shaped function. Its name is the **sigmoid** function. You only need the idea:

- Very negative score → probability near 0.
- Score 0 → probability 0.5.
- Very positive score → probability near 1.

### Step 3: probability becomes a prediction

`predict` turns the probability into 0 or 1. The rule: probability 0.5 or more → predict 1 (churn). Below 0.5 → predict 0 (stay). On Day 7 we will look at probabilities directly and question this 0.5 rule.

### Why numeric columns only today?

Logistic regression does math: it multiplies features by weights. It needs **numbers**. `contract_type` contains text: `month_to_month`, `one_year`, `two_year`. You cannot multiply text by a weight.

So today we use only the 5 numeric columns, like `X_numeric` from Day 2. Tomorrow (Day 6) we learn how to turn text into numbers properly and use all 6 features.

### One setting: max_iter

`LogisticRegression(max_iter=1000)` — `max_iter` is the maximum number of learning steps the model may take while adjusting weights. The default is 100, which is sometimes not enough. 1000 is a safe limit. It does not mean the model always takes 1000 steps. It stops earlier when the weights are good enough.

## 2. Worked example

Create `exercises/day05_worked.py`. First block: Day 3 split code. New code at the end.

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

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

numeric_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours"]
model = LogisticRegression(max_iter=1000)
model.fit(X_train[numeric_columns], y_train)
predictions = model.predict(X_val[numeric_columns])
print(predictions[:10])
print(sum(predictions))
print(accuracy_score(y_val, predictions))
```

Run it from inside `project/`:

```bash
python exercises/day05_worked.py
```

Exact output:

```text
[0 0 0 0 0 0 0 0 0 0]
95
0.767
```

Line by line (new lines only):

- `from sklearn.linear_model import LogisticRegression` — import the model.
- `numeric_columns = [...]` — the 5 numeric feature names. No `contract_type`, because it is text.
- `model = LogisticRegression(max_iter=1000)` — create the model. No weights yet. It has learned nothing.
- `model.fit(X_train[numeric_columns], y_train)` — learn weights from the 3,000 training customers. Note `X_train[numeric_columns]`: this selects the 5 numeric columns from `X_train`, the same list-selection skill from Day 2.
- `predictions = model.predict(X_val[numeric_columns])` — predict for the 1,000 validation customers, using the same 5 columns. Train and predict must use the same columns in the same order.
- `print(predictions[:10])` — first 10 predictions, all 0. Most customers are predicted to stay. That is normal when only 25% churn.
- `print(sum(predictions))` — 95. The model flagged 95 of 1,000 validation customers as churners. Compare with the dummy: it flagged 0.
- `print(accuracy_score(y_val, predictions))` — `0.767`, which is 76.7% accuracy.

Compare with Day 4 baseline: dummy 75.0% accuracy, 0 flagged. Logistic regression: 76.7% accuracy, 95 flagged. It beats the baseline, but not by much on accuracy. Remember the accuracy trap: accuracy moves slowly when classes are imbalanced. The model is doing something real — it flags 95 customers — but we need better metrics to judge it. That is Day 7.

Also remember: this model cannot see `contract_type`, which Day 1 showed is strongly connected to churn. Tomorrow we fix that.

## 3. Your turn

Create `exercises/day05.py`. Write the code yourself. Run the file after each step.

1. Write the Day 3 split code.
2. Make a list `three_columns` with only `tenure_months`, `support_tickets`, and `late_payments`. From Day 1, these three looked strongly connected to churn.
3. Create `LogisticRegression(max_iter=1000)`. Fit it on `X_train[three_columns]` and `y_train`. Predict on `X_val[three_columns]`.
4. Print `sum(predictions)` and the accuracy.
5. Create `notes/day05-first-model.md`. Write: dummy accuracy vs 5-column model accuracy vs your 3-column model accuracy. How many customers did each flag? Why did we drop `contract_type` today? Does using fewer columns always make a model worse? What does your result say?

## 4. Check yourself

Your output must contain:

- `72` — your 3-column model flagged 72 validation customers.
- Accuracy `0.77` (77.0%).

Interesting: the 3-column model (77.0%) scored slightly higher than the 5-column model (76.7%) on this validation set. The difference is small — 3 customers out of 1,000. Do not over-conclude from small differences. But learn the lesson: **more features do not automatically mean a better model**. We will return to this idea later in the course.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Your code is the worked example with `three_columns` instead of `numeric_columns`. The model lines — create, `fit`, `predict` — are the same.

</details>

Still stuck? Read the solution for Day 5 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"Logistic regression learns a weight per feature, adds them into a score, turns the score into a churn probability, and predicts churn when the probability is at least 0.5 — with numeric features only it reached 76.7% accuracy and flagged 95 customers, beating the 75% dummy baseline."

## Done when

- [ ] `exercises/day05.py` runs and prints `72` and `0.77`.
- [ ] `notes/day05-first-model.md` compares dummy, 5-column, and 3-column models with numbers.
- [ ] You can explain weight, score, probability, and the 0.5 rule in plain words.
- [ ] You can say why `contract_type` was dropped today.
