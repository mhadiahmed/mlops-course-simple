# Day 6 — Preprocessing pipeline: scaling, one-hot encoding, no skew

**Time:** ~6 hours · **You need:** Day 5 (logistic regression, numeric columns only) and Day 4 (baseline).

How to spend the time: read section 1 in two sittings — scaling and one-hot first, then ColumnTransformer, Pipeline, and skew (1.5 hours), type and run the worked example (1 hour), do your turn (1.5 hours), write notes on training/serving skew (45 min), then review Day 5 and compare all models so far (1 hour, with breaks).

## 1. The idea

Yesterday the model could not use `contract_type` because it is text. Also, our numeric columns live on very different scales: `monthly_charges` goes up to 150, `support_tickets` only up to 7. Today we fix both problems with **preprocessing**.

**Preprocessing** means preparing raw data into the form the model needs, before the model sees it. Two preprocessing steps today:

### Scaling numeric columns

**Scaling** means putting numeric columns on a similar scale, so no column dominates just because its numbers are big.

We use `StandardScaler`. For each numeric column, it does: subtract the column's average, then divide by the column's **spread** (how spread out the values are; the technical name is standard deviation). After scaling, each column has average 0 and spread 1. A value of 1.0 after scaling means "one spread above average", for every column. Now columns are comparable.

Analogy: converting temperatures from different units into one unit before comparing. The information is the same. The scale is now fair.

### One-hot encoding text columns

**One-hot encoding** turns a text column into 0/1 number columns. `contract_type` has 3 values, so it becomes 3 columns:

```text
contract_type     month_to_month  one_year  two_year
month_to_month    1               0         0
one_year          0               1         0
two_year          0               0         1
```

Each row has exactly one `1` and the rest `0`. That is why it is called "one-hot": one column is "hot" (1), the others are cold (0). Now the model can multiply these numbers by weights, like any numeric feature. It can learn, for example, a large positive weight for `month_to_month`.

We use `OneHotEncoder(handle_unknown="ignore")`. The setting `handle_unknown="ignore"` answers this question: in production, what if a new contract type appears that training never saw, like `three_year`? With `"ignore"`, the encoder outputs all zeros for that row instead of crashing. In production, not crashing matters.

### ColumnTransformer: different steps for different columns

Numeric columns need scaling. Text columns need one-hot encoding. `ColumnTransformer` applies different steps to different columns:

```python
prep = ColumnTransformer([
    ("num", StandardScaler(), numeric_columns),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["contract_type"]),
])
```

Each item is a tuple of three things: a name we choose (`"num"`, `"cat"`), the step, and the list of columns it applies to. `"cat"` is short for categorical. A **categorical** column holds categories, like contract types, not numbers you can average.

### Pipeline: preprocessing + model as one object

A **Pipeline** chains steps together: raw data goes in, preprocessing runs, then the model predicts. We build one object:

```python
model = Pipeline([
    ("prep", prep),
    ("model", LogisticRegression(max_iter=1000)),
])
```

Then `model.fit(X_train, y_train)` and `model.predict(X_val)` work exactly like Day 5. Inside, `fit` first learns the preprocessing (averages, spreads, contract categories) from training data, transforms the training data, and trains logistic regression on the result. `predict` applies the **same** learned preprocessing to validation data, then predicts.

### Why this matters: training/serving skew

**Training** is when the model learns. **Serving** is when the model makes predictions for real users in production. (You know this word from DevOps: serving traffic.)

**Training/serving skew** means the data is prepared one way during training and a different way during serving. Example: during training you scale `monthly_charges`, but in production someone forgets to scale it. The model receives numbers on the wrong scale and predicts badly. Nothing crashes. The model just silently gets worse. This is a classic production ML bug.

A Pipeline prevents skew. Preprocessing and model travel together as one object. The exact steps learned in training are the steps used in serving. There is no second, hand-written copy of the preprocessing code to forget or get wrong.

This is why MLOps engineers care about pipelines. It is not about model quality. It is about correctness in production.

## 2. Worked example

Create `exercises/day06_worked.py`. First block: Day 3 split code. New code at the end.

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
predictions = model.predict(X_val)
print(sum(predictions))
print(accuracy_score(y_val, predictions))
```

Run it from inside `project/`:

```bash
python exercises/day06_worked.py
```

Exact output:

```text
131
0.793
```

Line by line (new lines only):

- Imports: `ColumnTransformer`, `Pipeline`, `StandardScaler`, `OneHotEncoder`. Note they come from different parts of sklearn: `compose`, `pipeline`, `preprocessing`. You do not need to memorize paths today. You will type them often.
- `prep = ColumnTransformer([...])` — define preprocessing. Numeric columns get `StandardScaler`. `contract_type` gets `OneHotEncoder`. Nothing is learned yet. This is only a recipe.
- `model = Pipeline([("prep", prep), ("model", LogisticRegression(max_iter=1000))])` — chain preprocessing and model into one object. Each step has a name we choose.
- `model.fit(X_train, y_train)` — now learning happens. The scaler learns averages and spreads from `X_train`. The encoder learns the 3 contract categories. Then logistic regression learns weights on the prepared data: 5 scaled numeric columns + 3 one-hot columns = 8 numbers per customer.
- `predictions = model.predict(X_val)` — the pipeline applies the same preprocessing to `X_val`, then predicts. We pass raw `X_val`, with text contract types. The pipeline handles it.
- `print(sum(predictions))` — 131 customers flagged as churners. More than Day 5's 95.
- `print(accuracy_score(y_val, predictions))` — `0.793`, which is 79.3% accuracy.

Progress so far on validation: dummy 75.0%, numeric-only logistic 76.7%, full pipeline 79.3%. Adding `contract_type` helped a lot, exactly as Day 1 exploration suggested.

But remember Day 4. Accuracy is not the full story. Tomorrow we measure properly.

## 3. Your turn

Create `exercises/day06.py`. Write the code yourself. Run the file after each step.

1. Write the Day 3 split code.
2. Build a pipeline like the worked example, but with **only** the numeric step in `ColumnTransformer`. No `"cat"` step. This is a scaled numeric-only model inside a pipeline.
3. Fit on `X_train`, `y_train`. Predict on `X_val`. Print `sum(predictions)` and accuracy.
4. Create `notes/day06-pipeline.md`. Write: what scaling does; what one-hot encoding does; what training/serving skew is, with your own example; why a Pipeline prevents skew; the three validation accuracies so far (dummy, numeric-only, full pipeline).

## 4. Check yourself

Your output must contain:

- `95` — flagged customers.
- Accuracy `0.767` (76.7%).

Same as Day 5's unscaled numeric model. That is expected here: scaling alone did not change this model's predictions. The big jump to 79.3% came from adding `contract_type` through one-hot encoding. Scaling is still good practice: many models need it, and it makes weights comparable. But know which change caused which result. Change one thing at a time, measure, then conclude. That is engineering.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Your `ColumnTransformer` has one tuple: `("num", StandardScaler(), numeric_columns)`. The `Pipeline`, `fit`, and `predict` lines are the same as the worked example.

</details>

Still stuck? Read the solution for Day 6 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"A Pipeline bundles preprocessing with the model — scaling numeric columns and one-hot encoding `contract_type` — so training and serving prepare data identically, preventing training/serving skew; the full model reached 79.3% accuracy."

## Done when

- [ ] `exercises/day06.py` runs and prints `95` and `0.767`.
- [ ] `notes/day06-pipeline.md` explains scaling, one-hot encoding, skew, and why Pipeline prevents skew.
- [ ] You can say which change caused the jump from 76.7% to 79.3%, and how you know.
- [ ] You know the three scores: dummy 75.0%, numeric-only 76.7%, full pipeline 79.3%.
