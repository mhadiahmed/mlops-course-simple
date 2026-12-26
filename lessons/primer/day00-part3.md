# Primer 3 — Filtering rows and finding missing values

**Time:** ~1–1.5 hours · **You need:** Primer 1 and 2 (DataFrame, Series, `.mean()`, `.value_counts()`).

How to spend the time: read section 1 (20 min), type and run the worked example (30 min), do your turn (30 min), then write the filter pattern from memory on paper (10 min).

## 1. The idea

**Filtering** means keeping only the rows that pass a test. For example: keep only customers with 3 or more support tickets.

The pattern is:

```python
df[df["support_tickets"] >= 3]
```

Read it from the inside out:

1. `df["support_tickets"]` — the column (Primer 2).
2. `df["support_tickets"] >= 3` — a test for every row. For each customer, the answer is `True` (yes, 3 or more) or `False` (no).
3. `df[ ... ]` — keep only the rows where the test is `True`.

The result is a smaller DataFrame. It has the same columns, but fewer rows.

Analogy: this is a `WHERE` clause in SQL, or `grep` on a log file. You keep the lines that match.

Two more tools in this part:

- `len(...)` — how many rows are in a DataFrame. `len(df)` is 5,000. After filtering, `len(...)` tells you how many rows passed the test.
- Missing values. A **missing value** is an empty cell: we do not know the value. In real data this happens often. We must check for it before we trust the data.

Checking missing values uses two steps. Learn them separately:

1. `df.isna()` — `isna` asks, for every cell: "is this missing?" The answer is a table of `True` and `False`, same size as `df`. `True` means missing.
2. `.sum()` — add up each column. In pandas, `True` counts as 1 and `False` counts as 0. So `df.isna().sum()` gives, for each column, the number of missing values.

`isna()` also works on one column: `df["contract_type"].isna().sum()` counts missing values in that one column.

## 2. Worked example

Create `exercises/primer3_worked.py`:

```python
import pandas as pd

df = pd.read_csv("data/churn.csv")
many_tickets = df[df["support_tickets"] >= 3]
print(len(many_tickets))
print(df.isna().sum())
```

Run it from inside `project/`:

```bash
python exercises/primer3_worked.py
```

Exact output:

```text
600
customer_id        0
tenure_months      0
monthly_charges    0
support_tickets    0
late_payments      0
usage_hours        0
contract_type      0
churned            0
dtype: int64
```

Line by line:

- `many_tickets = df[df["support_tickets"] >= 3]` — filter. Keep customers with 3 or more support tickets. Save the smaller table as `many_tickets`.
- `print(len(many_tickets))` — 600 customers passed the test. So 600 of 5,000 customers opened 3 or more tickets.
- `print(df.isna().sum())` — missing values per column. Every column shows `0`. This data has no missing values. Good news, but we had to check. In a real job, never assume.
- The last line `dtype: int64` is extra information from pandas. Ignore it.

## 3. Your turn

Create `exercises/primer3.py`. Write the code yourself. Run the file after each step.

1. Import pandas and load `data/churn.csv` into `df`.
2. Print how many customers have 2 or more late payments. Use a filter on `late_payments` and `len()`. Run the file.
3. Print how many customers pay more than 90 per month. Filter on `monthly_charges` with `> 90`. Run the file.
4. Print the number of missing values in the `contract_type` column only. Run the file.

## 4. Check yourself

Your output must contain, in order:

- `624` — customers with 2 or more late payments.
- `1065` — customers who pay more than 90 per month.
- `0` — missing values in `contract_type`.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Step 2 is `print(len(df[df["late_payments"] >= 2]))`. Step 4 is `print(df["contract_type"].isna().sum())`.

</details>

Still stuck? Read the solution for Primer 3 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"Filtering keeps the rows that pass a test, like a SQL `WHERE` clause, and `df.isna().sum()` counts missing values in each column — this data has none."

## Done when

- [ ] `exercises/primer3.py` runs and prints `624`, `1065`, and `0`.
- [ ] You can read `df[df["support_tickets"] >= 3]` from the inside out and explain each part.
- [ ] You can explain `isna()` and `.sum()` as two separate steps.
