# Day 11: Data Validation — A Contract for Your Data

**Time:** ~6 hours · **You need:** Day 10 (modules and config), Week 1 (missing values with `isna`)

## 1. The idea

Your training code trusts the data.
It trusts that `churn.csv` has the right columns.
It trusts that `churned` is only 0 or 1.
It trusts that `tenure_months` is never negative.
Today the data is clean, so the trust works.
In a real job, data changes.
A column is renamed. A value becomes text. A label becomes 2.
If your code trusts bad data, the model trains on garbage.
The failure is silent. You find it weeks later.

**Silent** means no error message. The program runs and the result is wrong.
Silent failure is the worst kind.

### New words

- **Validation** means checking that data follows rules before you use it.
- A **schema** is the list of rules for data:
  which columns exist, what type each column has, which values are allowed.
- A **contract** is a promise between two sides.
  The data producer promises: "the data follows this schema".
  Your code promises: "I check the schema and stop if it is broken".
  DevOps analogy: this is like an API contract or a Terraform variable validation.
  Bad input fails fast, at the door, with a clear message.
- **Fail loudly** means stop with a clear error message.
  The opposite of silent failure.
  Loud failure is good. You see the problem immediately.
- **Raise** means your code creates an error on purpose.
  `raise ValueError("...")` stops the program with your message.
  `ValueError` means "a value is wrong".
- An **exception** is an error that stops normal flow.
  `raise` creates an exception.
- **Range** means the allowed smallest and largest values.
  Example: `tenure_months` between 0 and 120.
- **Unique** means each value appears one time.
  `customer_id` must be unique: one row per customer.

### The churn data contract

Your `validate_data(df)` function will check, in this order:

1. **Columns**: all 8 expected columns exist. No extra columns.
2. **Not empty**: at least 1 row.
3. **No missing values**: `isna` count is 0 in every column.
4. **Unique id**: no duplicate `customer_id`.
   **Duplicate** means the same value appears more than once.
5. **Types**: the 5 numeric features and `churned` are numeric.
   **Type** means the kind of value: number, text, and so on.
6. **Ranges**: each numeric feature is inside its allowed range.
7. **Allowed values**: `contract_type` is one of the 3 known contracts.
   `churned` is only 0 or 1.

Order matters.
Check columns first, because later checks need the columns to exist.
Check missing values before ranges, because a missing value breaks `min()` and `max()` logic.
Check types before ranges, because text cannot be compared with numbers.

The ranges are business rules, not only the values in today's file.
Today `tenure_months` goes from 1 to 72.
The contract allows 0 to 120.
A new customer with tenure 80 is fine.
A tenure of -5 is impossible. A tenure of 5000 is a data bug.
Use these exact ranges:

| Column | Allowed range |
|---|---|
| `tenure_months` | 0 to 120 |
| `monthly_charges` | 0 to 300 |
| `support_tickets` | 0 to 50 |
| `late_payments` | 0 to 31 |
| `usage_hours` | 0 to 744 |

`usage_hours` maximum is 744 because a month has at most 31 days,
and 31 × 24 = 744 hours.
A customer cannot use more hours than exist in a month.

Where does validation run?
Inside `load_data()`, right after reading the CSV.
Every user of `load_data()` gets checked data.
Nobody can forget the check.
DevOps analogy: this is a gate in the pipeline.
Bad data does not pass the gate.

## 2. Worked example

A small contract for orders, not churn.
Save this code as `project/exercises/day11_worked_example.py`.
Run it from the `project/` folder:

```bash
python exercises/day11_worked_example.py
```

```python
import pandas as pd


def validate_orders(df):
    if "order_id" not in df.columns:
        raise ValueError("Missing columns: ['order_id']")
    if "amount" not in df.columns:
        raise ValueError("Missing columns: ['amount']")
    if df["amount"].isna().any():
        raise ValueError("Missing values in amount")
    if df["amount"].min() < 0:
        raise ValueError("Column amount must be 0 or more")
    return True


good = pd.DataFrame({"order_id": [1, 2], "amount": [10.0, 25.5]})
print("Good data passed:", validate_orders(good))

bad = pd.DataFrame({"order_id": [1, 2], "amount": [10.0, -5.0]})
try:
    validate_orders(bad)
except ValueError as error:
    print("Bad data stopped:", error)
```

Exact output:

```text
Good data passed: True
Bad data stopped: Column amount must be 0 or more
```

Line by line:

- `validate_orders(df)` checks one DataFrame.
- `"order_id" not in df.columns` checks if the column exists.
- If a check fails, `raise ValueError(...)` stops the function with your message.
  The message names the problem. This is failing loudly.
- `df["amount"].isna().any()` is `True` if at least one value is missing.
  `.any()` means "is at least one value True?".
- `df["amount"].min() < 0` checks the smallest amount.
- If all checks pass, the function returns `True`.
- The good data passes. The print shows `True`.
- The bad data has amount -5.0.
  `try:` means "run this code, but be ready for an error".
  `except ValueError as error:` catches the error.
  **Catch** means the program does not crash; your code handles the error.
  Here you print the message.
  In `load_data()` you will not catch the error.
  You want training to stop. Loud failure.

## 3. Your turn

Work from the `project/` folder.
Today you change two modules and write one exercise script.

### Step 1: Add the contract to config.py

Add these settings to `src/churn_platform/config.py`:

- `EXPECTED_COLUMNS = [IDENTIFIER] + FEATURES + [LABEL]`
- `NUMERIC_RANGES`: a dictionary from the table in section 1.
  Example entry: `"tenure_months": (0, 120)`.
  `(0, 120)` is a **tuple**: a small fixed list of two values, low and high.
- `ALLOWED_CONTRACT_TYPES = {"month_to_month", "one_year", "two_year"}`
  The `{...}` form is a **set**: a collection with no duplicates.
- `ALLOWED_LABEL_VALUES = {0, 1}`

Check it:

```bash
PYTHONPATH=src python -c "from churn_platform.config import EXPECTED_COLUMNS; print(EXPECTED_COLUMNS)"
```

Expected output:

```text
['customer_id', 'tenure_months', 'monthly_charges', 'support_tickets', 'late_payments', 'usage_hours', 'contract_type', 'churned']
```

### Step 2: Write validate_data() in data.py

Add a function `validate_data(df)` to `src/churn_platform/data.py`.
It returns `True` if the data is good.
It raises `ValueError` with an exact message if the data is bad.
Write the checks in this order.
Use these exact message formats:

1. Missing columns: `f"Missing columns: {missing}"`
   where `missing` is the list of expected columns not in `df.columns`.
2. Extra columns: `f"Unexpected columns: {extra}"`
   where `extra` is the list of columns in `df` that are not expected.
3. Empty data: `"Data is empty: 0 rows"` if `len(df) == 0`.
4. Missing values, per column:
   `f"Missing values in {column}: {count}"`
   where `count = int(df[column].isna().sum())`.
5. Duplicate id: `f"Duplicate values in {IDENTIFIER}"`
   if `df[IDENTIFIER].duplicated().any()`.
   `.duplicated()` marks rows whose id appeared before.
6. Numeric types, for `NUMERIC_FEATURES + [LABEL]`:
   `f"Column {column} must be numeric"`
   if `not pd.api.types.is_numeric_dtype(df[column])`.
   `is_numeric_dtype` answers: "is this column numeric?".
7. Ranges, for each item in `NUMERIC_RANGES`:
   `f"Column {column} must be between {low} and {high}"`
   if `df[column].min() < low or df[column].max() > high`.
8. Contract values: `f"Unknown contract_type values: {bad}"`
   where `bad = sorted(set(df["contract_type"]) - ALLOWED_CONTRACT_TYPES)`.
   `set(A) - set(B)` means "values in A that are not in B".
9. Label values: `f"Unknown churned values: {bad}"`
   where `bad = sorted(set(df[LABEL]) - ALLOWED_LABEL_VALUES)`.

Import the new settings from `churn_platform.config`.
Write the checks one at a time.
After each two or three checks, run the training module.
Good data must still pass:

```bash
PYTHONPATH=src python -m churn_platform.train
```

### Step 3: Call validation inside load_data()

Change `load_data()` so it validates before returning:

```python
def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    validate_data(df)
    return df
```

Run training again. The output must not change.
Good data passes the gate. Nothing else changes.

### Step 4: Test with bad data

Create `project/exercises/day11_bad_data.py`.
This script breaks the data on purpose, one fault at a time.
**Fault** means one specific problem.
Start from this skeleton and write the `TODO` parts:

```python
import pandas as pd

from churn_platform.config import DATA_PATH
from churn_platform.data import validate_data


def check(name, df):
    try:
        validate_data(df)
        print(f"{name}: passed")
    except ValueError as error:
        print(f"{name}: stopped - {error}")


df = pd.read_csv(DATA_PATH)
check("Good data", df)

# TODO 1: drop the tenure_months column. check("Missing column", bad)
# TODO 2: copy df, set churned of row 0 to 2. check("Bad label", bad)
# TODO 3: copy df, set tenure_months of row 0 to -5. check("Negative tenure", bad)
# TODO 4: copy df, set contract_type of row 0 to "weekly". check("Unknown contract", bad)
# TODO 5: copy df, set monthly_charges of row 0 to None. check("Missing value", bad)
# TODO 6: copy df, add a column extra_column with value 1. check("Extra column", bad)
```

Notes for your code:

- Read the raw CSV with `pd.read_csv(DATA_PATH)`, not `load_data()`.
  You need raw data so you can break it.
  `load_data()` would stop you before the experiment starts.
- Always start from `df.copy()` before changing a value.
  `bad.loc[0, "churned"] = 2` sets row 0, column `churned`, to 2.
- Setting a value to `None` makes it missing.

Run it:

```bash
PYTHONPATH=src python exercises/day11_bad_data.py
```

### Step 5: Write your notes

Create `project/notes/day11.md`.
Answer in short sentences:

1. What is a data contract?
2. Why is silent failure worse than loud failure?
3. Why does validation run inside `load_data()`?
4. Why check columns before ranges?
5. Give one example of bad churn data that your contract catches,
   and one example it does not catch.

## 4. Check yourself

`PYTHONPATH=src python exercises/day11_bad_data.py` must print exactly:

```text
Good data: passed
Missing column: stopped - Missing columns: ['tenure_months']
Bad label: stopped - Unknown churned values: [2]
Negative tenure: stopped - Column tenure_months must be between 0 and 120
Unknown contract: stopped - Unknown contract_type values: ['weekly']
Missing value: stopped - Missing values in monthly_charges: 1
Extra column: stopped - Unexpected columns: ['extra_column']
```

And training must still work with the same output as Day 10:

```bash
PYTHONPATH=src python -m churn_platform.train
```

Validation accuracy must still be 0.793 and ROC-AUC 0.773.
Good data passes. Bad data stops with a clear message.
That is the whole goal.

Also run the week checks from the `project/` folder:

```bash
python checks/run_checks.py --week 2
```

## 5. Hint

<details>
<summary>Hint for validate_data (open only if you are stuck)</summary>

The first check looks like this:

```python
def validate_data(df):
    missing = [column for column in EXPECTED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    # ... more checks ...
    return True
```

`[column for column in EXPECTED_COLUMNS if ...]` builds a list.
It keeps only the columns where the condition is true.
The range check loops over the dictionary:

```python
for column, (low, high) in NUMERIC_RANGES.items():
    if df[column].min() < low or df[column].max() > high:
        raise ValueError(f"Column {column} must be between {low} and {high}")
```

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 11).

## 6. Say it simply

"I validate data against a schema contract for columns, types, ranges, and allowed values inside load_data, so bad data fails loudly with a clear message instead of silently training a broken model."

## Done when

- [ ] `config.py` contains `EXPECTED_COLUMNS`, `NUMERIC_RANGES`, and the allowed-value sets.
- [ ] `validate_data(df)` in `data.py` checks columns, missing values, duplicates, types, ranges, and allowed values, in order.
- [ ] `load_data()` calls `validate_data()` before returning.
- [ ] `exercises/day11_bad_data.py` prints the exact output in section 4.
- [ ] Training output is unchanged from Day 10.
- [ ] `notes/day11.md` answers the five questions.
- [ ] You ran `python checks/run_checks.py --week 2`.
