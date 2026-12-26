# Day 4 — The baseline: a dummy model and the accuracy trap

**Time:** ~6 hours · **You need:** Day 3 (train/validation/test split) and Day 2 (`X`, `y`).

How to spend the time: read section 1 (1 hour), type and run the worked example (1 hour), do your turn (1.5 hours), write the accuracy-trap explanation in notes (45 min), then review Days 1–3 and re-type the split code from memory (1.5 hours, with breaks).

## 1. The idea

Today we build our first "model". It is a very stupid model, on purpose.

First, two words every model uses:

- `fit` — the model **learns** from training data. You give it `X_train` and `y_train`. It studies the examples.
- `predict` — the model **answers** for new data. You give it `X_val`. It returns one prediction per customer: 0 or 1.

Analogy: `fit` is studying. `predict` is taking the exam.

### Baseline and dummy model

A **baseline** is a simple starting score. Every real model must beat the baseline. If it cannot, the real model is useless, no matter how complex it is.

Our baseline is a **dummy model**. "Dummy" means fake, not smart. Our dummy uses the strategy `most_frequent`: always predict the most common label in the training data. In `y_train`, 0 (stayed) is most common: 2,251 vs 749. So this dummy predicts **0 for every customer**. It ignores all features. It does not even look at the customer.

That sounds useless. It is still important, for two reasons:

1. It gives us the score to beat.
2. It exposes a trap in how we measure success.

### Accuracy

**Accuracy** is the fraction of predictions that are correct:

```text
accuracy = correct predictions / all predictions
```

If a model is right 750 times out of 1,000, accuracy is 0.75, or 75%.

### The accuracy trap

Our validation set has 750 customers who stayed and 250 who churned. The dummy predicts "stayed" for everyone. So it is right 750 times. Accuracy = 750 / 1,000 = **75.0%**.

75% sounds like a decent score. But the dummy found **zero** churners. For the business, finding churners is the whole point. A model that finds nobody is worthless, even at 75% accuracy.

This happens when one class is much more common than the other. Here stayed (75%) is 3 times more common than churned (25%). We say the classes are **imbalanced**. With imbalanced classes, accuracy alone can lie.

So we need another way to look at results. One plain question: **of all the real churners, how many did we catch?** This idea is called **recall**. Today, keep it in plain words only:

- Real churners in validation: 250.
- Churners the dummy caught: 0.
- Recall in plain words: 0 out of 250. Terrible.

We will compute recall properly on Day 7. Today, just remember: accuracy can look good while recall is zero.

Engineering analogy: a health check that always says "OK" is right most of the time, because the system is usually up. But it never catches a real outage. Accuracy is high. Usefulness is zero.

## 2. Worked example

Create `exercises/day04_worked.py`. The first block is the Day 3 split code. The new code is at the end.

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

from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score

model = DummyClassifier(strategy="most_frequent")
model.fit(X_train, y_train)
predictions = model.predict(X_val)
print(predictions[:10])
print(accuracy_score(y_val, predictions))
```

Run it from inside `project/`:

```bash
python exercises/day04_worked.py
```

Exact output:

```text
[0 0 0 0 0 0 0 0 0 0]
0.75
```

Line by line (new lines only):

- `from sklearn.dummy import DummyClassifier` — import the dummy model. **Classifier** means a model that predicts a class, like 0 or 1. Our problem is classification: churned or not.
- `from sklearn.metrics import accuracy_score` — import the accuracy tool. A **metric** is a number that measures how good predictions are.
- `model = DummyClassifier(strategy="most_frequent")` — create the dummy. Strategy: always predict the most frequent label.
- `model.fit(X_train, y_train)` — learn from training data. For this dummy, "learning" is only counting: 0 is most frequent.
- `predictions = model.predict(X_val)` — predict for the 1,000 validation customers. `predictions` is a NumPy array of 1,000 numbers, each 0 or 1.
- `print(predictions[:10])` — first 10 predictions. All zeros, as expected. In fact all 1,000 are zero.
- `print(accuracy_score(y_val, predictions))` — compare predictions with true labels. Output `0.75`. The dummy is 75.0% accurate and catches 0 of 250 churners.

This is our baseline: **75.0% accuracy, 0 churners caught**. Every later model must beat this in a way that matters.

## 3. Your turn

Create `exercises/day04.py`. Write the code yourself. Run the file after each step.

1. Write the Day 3 split code.
2. Create the dummy model with `strategy="most_frequent"`. Fit it on `X_train`, `y_train`. Predict on `X_val`.
3. Print `sum(predictions)`. Predictions are 0s and 1s, so the sum counts how many customers the model **flagged** as churners. (Flagged means marked for attention.)
4. Print `y_val.value_counts()` to see how many real churners there are.
5. Print the accuracy with `accuracy_score`.
6. Create `notes/day04-baseline.md`. Write: the baseline accuracy; how many churners were caught out of how many; why 75% accuracy is misleading here; what score a real model must beat, and why beating accuracy alone is not enough.

## 4. Check yourself

Your output must contain:

- `0` — the dummy flagged 0 customers as churners.
- Validation labels: `0` appears 750 times, `1` appears 250 times.
- Accuracy `0.75` (75.0%).

Your notes must say, in your own words: the dummy catches 0 of 250 churners, so recall is zero in plain words, and accuracy is high only because most customers stay.

## 5. Hint

<details>
<summary>Click for a hint</summary>

The model code is three lines: create `DummyClassifier(strategy="most_frequent")`, then `model.fit(X_train, y_train)`, then `predictions = model.predict(X_val)`.

</details>

Still stuck? Read the solution for Day 4 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"A dummy model that always predicts 'stayed' scores 75% accuracy but catches 0 of 250 churners, so with imbalanced classes accuracy alone lies and every real model must beat this baseline in a useful way."

## Done when

- [ ] `exercises/day04.py` runs and prints `0`, the label counts, and `0.75`.
- [ ] `notes/day04-baseline.md` explains the accuracy trap in your own words.
- [ ] You can explain `fit` and `predict` with the studying/exam analogy.
- [ ] You know the baseline to beat: 75.0% accuracy, 0 churners caught.
