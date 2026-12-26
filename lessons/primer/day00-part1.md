# Primer 1 — pandas: a table in Python

**Time:** ~1–1.5 hours · **You need:** nothing before this. Work inside the `project/` folder for every lesson.

How to spend the time: read section 1 slowly (15 min), type and run the worked example yourself (30 min), do your turn (30 min), then close the lesson and say the idea out loud in your own words (10 min).

## 1. The idea

**pandas** is a Python library for working with tables. A table is data in rows and columns, like a database table or a spreadsheet.

Our data is in a file: `data/churn.csv`. A **CSV file** is a text file. Each line is one row. Commas separate the columns. The first line has the column names.

When pandas loads a table, the table is called a **DataFrame**. Think of it this way:

- CSV file = the table saved on disk.
- DataFrame = the same table loaded in Python memory.

We will use only four things in this part:

1. `read_csv` — load a CSV file into a DataFrame.
2. `shape` — how many rows and columns the table has.
3. `columns` — the column names.
4. `head()` — show the first rows. By default it shows 5 rows.

Analogy from DevOps: this is like `kubectl get pods` for data. First you look at what exists. You do not change anything yet.

One new word: **churn**. A customer churns when they leave the company and stop paying. Our project predicts which customers will churn.

## 2. Worked example

Create the file `exercises/primer1_worked.py` and type this code. Do not copy and paste. Typing helps you learn.

```python
import pandas as pd

df = pd.read_csv("data/churn.csv")
print(df.shape)
print(df.columns)
print(df.head())
```

Run it from inside the `project/` folder:

```bash
python exercises/primer1_worked.py
```

Exact output:

```text
(5000, 8)
Index(['customer_id', 'tenure_months', 'monthly_charges', 'support_tickets',
       'late_payments', 'usage_hours', 'contract_type', 'churned'],
      dtype='str')
  customer_id  tenure_months  ...  contract_type  churned
0      C00000              7  ...        two_year        0
1      C00001             56  ...        one_year        0
2      C00002             48  ...  month_to_month        0
3      C00003             32  ...  month_to_month        0
4      C00004             32  ...        one_year        0

[5 rows x 8 columns]
```

Line by line:

- `import pandas as pd` — load pandas. `pd` is the short name everyone uses. It is only a shortcut.
- `df = pd.read_csv("data/churn.csv")` — load the file. `df` is our DataFrame. `df` is also just a name we chose.
- `print(df.shape)` — `shape` is `(rows, columns)`. Output `(5000, 8)` means 5,000 rows and 8 columns. One row is one customer.
- `print(df.columns)` — the 8 column names. Do not worry about the word `Index` or `dtype='str'`. They are extra information from pandas. Read only the names for now.
- `print(df.head())` — the first 5 rows. The `...` in the middle means pandas hid some columns because the screen is not wide. The data is still there. Your screen may show more columns. The rows are the same.
- The numbers `0, 1, 2, 3, 4` on the left are row numbers. pandas adds them. They are not in the CSV file.

Read the column names and guess what each one means:

- `customer_id` — an ID for the customer, like `C00000`.
- `tenure_months` — how many months the customer has been with the company. **Tenure** means how long someone has been a customer.
- `monthly_charges` — how much the customer pays every month.
- `support_tickets` — how many support tickets the customer opened.
- `late_payments` — how many times the customer paid late.
- `usage_hours` — how many hours the customer used the product.
- `contract_type` — `month_to_month`, `one_year`, or `two_year`.
- `churned` — `1` if the customer left, `0` if the customer stayed.

## 3. Your turn

Create a new file: `exercises/primer1.py`. Write the code yourself. Run the file after each step.

1. Import pandas as `pd`.
2. Load `data/churn.csv` into a variable called `df`.
3. Print `df.shape`. Run the file.
4. Print only the first 3 rows. Hint: `head()` can take a number. Run the file.
5. Look at the output. In your head, answer: how many customers are in the data? How many columns describe each customer?

## 4. Check yourself

Your output must contain:

- `(5000, 8)` — 5,000 customers, 8 columns.
- Exactly 3 data rows, for customers `C00000`, `C00001`, and `C00002`.
- The last line of the table output says `[3 rows x 8 columns]`.

## 5. Hint

<details>
<summary>Click for a hint</summary>

For step 4, write `print(df.head(3))`. The number inside `head()` is the number of rows you want.

</details>

Still stuck? Read the solution for Primer 1 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"pandas loads a CSV file into a DataFrame, which is a table in memory; `shape`, `columns`, and `head()` let me inspect it before I do anything else."

## Done when

- [ ] `exercises/primer1_worked.py` runs and prints `(5000, 8)`.
- [ ] `exercises/primer1.py` runs and shows exactly 3 rows.
- [ ] You can say what a DataFrame is, without looking.
- [ ] You can say what each of the 8 columns means.
