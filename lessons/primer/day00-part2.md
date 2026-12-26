# Primer 2 — One column: Series, mean, and counting values

**Time:** ~1–1.5 hours · **You need:** Primer 1 (DataFrame, `read_csv`, `shape`, `columns`, `head`).

How to spend the time: read section 1 (15 min), type and run the worked example (30 min), do your turn (30 min), then explain the 0/1 mean idea out loud with your own small example (10 min).

## 1. The idea

In Primer 1 you used the whole table. Now we take **one column** out of the table.

One column in pandas is called a **Series**. Think of it this way:

- DataFrame = the whole table.
- Series = one column from the table, with a name.

You take a column out with square brackets and the column name in quotes:

```python
df["monthly_charges"]
```

This is like selecting one field from every record, for example `SELECT monthly_charges FROM customers` in SQL.

Two things we can do with a Series in this part:

1. `.mean()` — the average of the numbers in the column. Add all numbers, divide by how many numbers there are.
2. `.value_counts()` — count how many times each different value appears. The most common value comes first.

One important idea. Our `churned` column has only `0` and `1`. The mean of a 0/1 column is a **rate**. A rate tells you what fraction of the rows are `1`.

Small example with 4 customers: `1, 0, 1, 0`. The mean is `(1 + 0 + 1 + 0) / 4 = 0.5`. So the rate is `0.5`, which is 50%. Half of the customers churned.

Remember this. We will use it in almost every lesson: **mean of a 0/1 column = rate of 1s**.

## 2. Worked example

Create `exercises/primer2_worked.py`:

```python
import pandas as pd

df = pd.read_csv("data/churn.csv")
print(df["monthly_charges"].mean())
print(df["support_tickets"].value_counts())
```

Run it from inside `project/`:

```bash
python exercises/primer2_worked.py
```

Exact output:

```text
70.482026
support_tickets
1    1829
0    1452
2    1119
3     419
4     137
5      32
6      11
7       1
Name: count, dtype: int64
```

Line by line:

- `df["monthly_charges"]` — take the `monthly_charges` column out of the table. This is a Series.
- `.mean()` — the average monthly charge. Output `70.482026` means customers pay about 70.48 per month on average. The many decimal digits are normal. We read it as "about 70.5".
- `df["support_tickets"].value_counts()` — count each value in the `support_tickets` column.
- Read the output like this: value `1` appears 1,829 times. Value `0` appears 1,452 times. Value `7` appears only 1 time.
- So most customers open 0 or 1 support tickets. Very few open many tickets.
- The last line, `Name: count, dtype: int64`, is extra information from pandas. Ignore it for now.

## 3. Your turn

Create `exercises/primer2.py`. Write the code yourself. Run the file after each step.

1. Import pandas and load `data/churn.csv` into `df`.
2. Print the mean of the `churned` column. This is the churn rate. Run the file.
3. Print `value_counts()` for the `churned` column. Run the file.
4. Print `value_counts()` for the `contract_type` column. Run the file.
5. Answer in your head: what percent of customers churned? Which contract type is most common?

## 4. Check yourself

Your output must contain:

- Churn rate: `0.2496`. That is 24.96%, so about 1 in 4 customers churned.
- `churned` counts: `0` appears 3,752 times, `1` appears 1,248 times. Check: 3,752 + 1,248 = 5,000. And 1,248 / 5,000 = 0.2496. The mean and the counts agree.
- `contract_type` counts: `month_to_month` 2,775, `one_year` 1,471, `two_year` 754.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Step 2 is `print(df["churned"].mean())`. Steps 3 and 4 use the same pattern with `.value_counts()` at the end instead of `.mean()`.

</details>

Still stuck? Read the solution for Primer 2 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"A Series is one column; `.mean()` gives its average, `.value_counts()` counts each value, and the mean of a 0/1 column is the rate of 1s — here the churn rate is 24.96%."

## Done when

- [ ] `exercises/primer2.py` runs and prints `0.2496` for the churn rate.
- [ ] You can explain why the mean of a 0/1 column is a rate, using the `1, 0, 1, 0` example.
- [ ] You know the most common contract type is `month_to_month` with 2,775 customers.
