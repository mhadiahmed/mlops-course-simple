Day 0 Primer notes

Part 1: Loading and viewing data
- pd.read_csv("data/churn.csv") loads the CSV into a DataFrame (a table).
- df.head() shows the first 5 rows.
- df.shape shows (rows, columns). Ours: (5000, 8).
- df.columns shows the column names.

Part 2: One column
- df["column_name"] selects one column (a Series).
- .mean() = average = sum / count.
- If the column is 0/1, the mean is a rate.
  Example: (1 + 0 + 1 + 0) / 4 = 0.5 = 50%.
- .value_counts() counts how many times each value appears.

Part 3: Filtering and missing values
- Filtering keeps only rows that pass a condition, like WHERE in SQL.
  Example: df[df["contract_type"] == "two_year"]
- df.isna() marks missing values (True/False per cell).
- df.isna().sum() counts missing values in each column.

Part 4: groupby, NumPy, seed
- groupby("contract_type")["churned"].mean()
  groupby splits customers into groups by contract type,
  then mean of churned (0/1) gives the churn rate per group.
  Example: 0.325 = 32.5% of month-to-month customers left.
  Finding: longer contract = lower churn rate.
- np.array([2, 4, 6, 8]) is like a Python list, but only numbers,
  all the same type. Math on it is fast.
- np.mean(...) = average. Mean of [2, 4, 6, 8] is 5.0.
- rng = np.random.default_rng(7) makes random numbers from seed 7.
  Same seed = same numbers every run.
  A fixed seed makes experiments reproducible.