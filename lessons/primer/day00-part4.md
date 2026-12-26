# Primer 4 — Grouping rows, and NumPy basics

**Time:** ~1–1.5 hours · **You need:** Primer 1–3 (DataFrame, Series, mean, value_counts, filtering, missing values).

How to spend the time: read section 1 (20 min), type and run the worked example (30 min), do your turn (30 min), then explain groupby and seed out loud (10 min).

## 1. The idea

This part has two ideas: **groupby** in pandas, and the first steps in **NumPy**.

### Groupby: one answer per group

Until now, `.mean()` gave one number for the whole column. Often we want one number **per group**. For example: average tenure for each contract type.

The pattern is:

```python
df.groupby("contract_type")["tenure_months"].mean()
```

Read it in steps:

1. `df.groupby("contract_type")` — split the rows into groups. One group for `month_to_month`, one for `one_year`, one for `two_year`.
2. `["tenure_months"]` — in each group, take the `tenure_months` column.
3. `.mean()` — compute the mean inside each group.

Analogy: this is `GROUP BY` in SQL. Split, then compute one number per group.

### NumPy: numbers for machines

**NumPy** is a Python library for fast math on numbers. Machine learning libraries use NumPy under the hood, so you will see it often.

The main NumPy object is an **array**. An array is like a Python list of numbers:

- Python list: `[10, 20, 30]` — a general container. It can hold anything.
- NumPy array: `np.array([10, 20, 30])` — only numbers, all the same type. Math on the whole array is fast.

`np.mean(...)` gives the average of an array, like `.mean()` on a Series.

### Random numbers and seed

Sometimes we need random numbers, for example to shuffle data. Computers make "random" numbers with a formula. The formula starts from a starting number called a **seed**.

- Same seed → same random numbers, every time.
- Different seed → different random numbers.

This is very important in ML. With a fixed seed, your experiment is **reproducible**: you run it again and get the same result. Like pinning a Docker image version instead of using `latest`.

In NumPy we write:

```python
rng = np.random.default_rng(42)
rng.integers(1, 7, size=5)
```

- `np.random.default_rng(42)` — create a random number generator with seed 42. `rng` is short for "random number generator".
- `rng.integers(1, 7, size=5)` — give me 5 random whole numbers. Each number is at least 1 and less than 7, so 1 to 6. Like rolling a die 5 times. The top number, 7, is not included. This is the same rule as Python `range`.

The number 42 is not special. People use it often as a joke. Any number works as a seed.

## 2. Worked example

Create `exercises/primer4_worked.py`:

```python
import pandas as pd
import numpy as np

df = pd.read_csv("data/churn.csv")
print(df.groupby("contract_type")["tenure_months"].mean())

scores = np.array([10, 20, 30])
print(scores)
print(np.mean(scores))

rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=5))
```

Run it from inside `project/`:

```bash
python exercises/primer4_worked.py
```

Exact output:

```text
contract_type
month_to_month    36.182342
one_year          36.549966
two_year          36.956233
Name: tenure_months, dtype: float64
[10 20 30]
20.0
[1 5 4 3 3]
```

Line by line:

- `import numpy as np` — load NumPy. `np` is the short name everyone uses.
- `df.groupby("contract_type")["tenure_months"].mean()` — average tenure per contract type. The three numbers are almost the same: about 36.2, 36.5, and 37.0 months. So tenure does not depend much on contract type. "Almost the same" is also a useful finding.
- `scores = np.array([10, 20, 30])` — make a NumPy array from a Python list.
- `print(scores)` — an array prints without commas: `[10 20 30]`. A list would print `[10, 20, 30]`. This small difference helps you see which one you have.
- `print(np.mean(scores))` — the average is `20.0`.
- `rng = np.random.default_rng(42)` — random generator with seed 42.
- `print(rng.integers(1, 7, size=5))` — output `[1 5 4 3 3]`. Run the file again. You get the same numbers, because the seed is the same.

## 3. Your turn

Create `exercises/primer4.py`. Write the code yourself. Run the file after each step.

1. Import pandas as `pd` and NumPy as `np`. Load `data/churn.csv` into `df`.
2. Print the mean of `churned` for each `contract_type`. Remember: mean of a 0/1 column is a rate. So this gives the churn rate per contract type. Run the file.
3. Print `np.mean` of the array `[2, 4, 6, 8]`. Run the file.
4. Make a random generator with seed `7`. Print 5 random whole numbers from 1 to 6. Run the file twice. The numbers must be the same both times.

## 4. Check yourself

Your output must contain:

- Churn rate by contract: `month_to_month` about `0.325045` (32.5%), `one_year` about `0.191706` (19.2%), `two_year` about `0.084881` (8.5%).
- `5.0` for the mean of `[2, 4, 6, 8]`.
- `[6 4 5 6 4]` for seed 7. Different seed, different numbers. Same seed, same numbers.

Read the churn result carefully. Month-to-month customers churn at 32.5%. Two-year customers churn at only 8.5%. Contract type looks strongly connected to churn. This is your first real finding about the data.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Step 2 is `print(df.groupby("contract_type")["churned"].mean())`. It is the worked example with `churned` instead of `tenure_months`.

</details>

Still stuck? Read the solution for Primer 4 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"`groupby` splits rows into groups and computes one number per group — churn is 32.5% for month-to-month contracts but only 8.5% for two-year contracts — and a fixed random seed makes results reproducible."

## Done when

- [ ] `exercises/primer4.py` runs and prints the three churn rates: about 0.325, 0.192, and 0.085.
- [ ] You can explain the difference between a Python list and a NumPy array.
- [ ] You can explain what a seed is and why ML work needs one.
- [ ] Primer finished. You can load a table, take a column, filter rows, check missing values, and group rows. Day 1 uses only these skills.
