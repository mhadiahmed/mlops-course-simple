# Day 2 — Features, label, and identifier: X and y

**Time:** ~6 hours · **You need:** Primer 1–4 and Day 1 (exploring the churn data).

How to spend the time: read section 1 carefully — the words today are used in every later lesson (1 hour), type and run the worked example (45 min), do your turn (1.5 hours), write the definitions in your own words in notes (1 hour), then review Day 1 findings and connect them to today's words (1.5 hours, with breaks).

## 1. The idea

A model learns from examples. Each example is one customer. For each customer, some columns are **inputs** and one column is the **answer** we want to predict. Today we give these columns their ML names.

Three new words:

1. **Feature** — an input column. The model uses features to make a prediction. Example: `tenure_months`, `monthly_charges`, `contract_type`.
2. **Label** — the answer column. The thing we want to predict. Here the label is `churned`: 1 if the customer left, 0 if they stayed. The label is also called the **target**. Same idea, two names.
3. **Identifier** — a column that only names the row. Here `customer_id` is an identifier. It tells us *which* customer, but nothing about *how* the customer behaves.

Why is `customer_id` not a feature? Think like an engineer. The ID is like a database primary key. `C00001` and `C00002` are different customers, but the ID number itself has no meaning about churn. A model that memorizes IDs learns nothing useful for new customers. New customers will have new IDs the model has never seen.

Why is `churned` not a feature? Because it is the answer. If the model could see the answer as an input, prediction would be trivial and useless. In real life, when we predict for a customer today, we do not know yet if they will churn. Using the answer as an input is a serious mistake. It has a name: **leakage**. Leakage means information from the answer leaks into the inputs. Remember the word. Interviewers love to ask about it.

So our 8 columns split into three groups:

- Identifier (1 column): `customer_id` — we keep it to know who is who, but the model does not use it.
- Features (6 columns): `tenure_months`, `monthly_charges`, `support_tickets`, `late_payments`, `usage_hours`, `contract_type`.
- Label (1 column): `churned`.

By convention, we use two variable names:

- `X` (capital X) — the feature table. All feature columns, all rows.
- `y` (small y) — the label column.

Why capital `X` and small `y`? `X` is a table (many columns), `y` is one column. In math, capital letters often mean tables of numbers. Every ML engineer uses `X` and `y`, so we use them too.

One new pandas skill. In Primer 2 you selected one column with a name in quotes: `df["churned"]`. To select **several** columns, put a **list** of names inside the brackets:

```python
feature_columns = ["tenure_months", "monthly_charges"]
X = df[feature_columns]
```

`feature_columns` is a normal Python list of strings. `df[feature_columns]` gives a smaller DataFrame with only those columns, in that order. Keeping the column names in a list is good engineering: the list is one clear place that defines what the model uses. Later, in production, the same list must be used again. Remember this.

## 2. Worked example

Create `exercises/day02_worked.py`:

```python
import pandas as pd

df = pd.read_csv("data/churn.csv")
feature_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours", "contract_type"]
X = df[feature_columns]
y = df["churned"]
print(X.shape)
print(y.shape)
print(X.head(3))
```

Run it from inside `project/`:

```bash
python exercises/day02_worked.py
```

Exact output:

```text
(5000, 6)
(5000,)
   tenure_months  monthly_charges  ...  usage_hours   contract_type
0              7            60.60  ...         49.8        two_year
1              56            58.55  ...         45.0        one_year
2              48            89.22  ...         23.3  month_to_month
```

Line by line:

- `feature_columns = [...]` — the list of 6 feature names. Note what is **not** in the list: `customer_id` (identifier) and `churned` (label).
- `X = df[feature_columns]` — select those 6 columns. `X` is a DataFrame with 5,000 rows and 6 columns.
- `y = df["churned"]` — select the label column. `y` is a Series.
- `print(X.shape)` — `(5000, 6)`: 5,000 customers, 6 features.
- `print(y.shape)` — `(5000,)`: 5,000 labels. The comma with nothing after it means "one dimension". A Series has only rows, no columns. This is normal.
- `print(X.head(3))` — first 3 rows of `X`. The `...` means pandas hid middle columns to fit the screen, as in Primer 1.

Check the logic: row 0 of `X` and row 0 of `y` describe the same customer. `X` says: tenure 7 months, charges 60.60, contract `two_year`. `y` row 0 says `0`: this customer stayed. The model will learn patterns like "customers who look like this usually stay".

## 3. Your turn

Create `exercises/day02.py`. Write the code yourself. Run the file after each step.

1. Load the data into `df`.
2. Make a list called `numeric_columns` with the 5 number features only: `tenure_months`, `monthly_charges`, `support_tickets`, `late_payments`, `usage_hours`. Leave out `contract_type` for now, because it contains text, not numbers. We will handle text on Day 6.
3. Select those columns into `X_numeric`. Select `churned` into `y`.
4. Print `X_numeric.shape`, `y.shape`, and `X_numeric.head(3)`. Run the file.
5. Create `notes/day02-definitions.md`. Write, in your own words: what is a feature, a label, an identifier? Why is `customer_id` excluded? Why is `churned` not a feature? What is leakage?

## 4. Check yourself

Your output must contain:

- `X_numeric.shape` is `(5000, 5)` — 5,000 customers, 5 numeric features.
- `y.shape` is `(5000,)`.
- `X_numeric.head(3)` shows rows 0, 1, 2 with tenure 7, 56, 48 and charges 60.60, 58.55, 89.22. All 5 columns fit on screen this time, so there is no `...`.

Your notes must say, in your own words: the identifier names the row but teaches the model nothing; the label is the answer, and using it as an input is leakage.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Step 3 is `X_numeric = df[numeric_columns]` and `y = df["churned"]`. One uses a list, the other uses one name in quotes.

</details>

Still stuck? Read the solution for Day 2 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"Features are the inputs, the label is the answer we predict, and the identifier only names the row — so `X` holds the 6 feature columns, `y` holds `churned`, and `customer_id` is excluded."

## Done when

- [ ] `exercises/day02.py` runs and prints `(5000, 5)` and `(5000,)`.
- [ ] `notes/day02-definitions.md` defines feature, label, identifier, and leakage in your own words.
- [ ] You can say which of the 8 columns is the identifier, which 6 are features, and which is the label — without looking.
