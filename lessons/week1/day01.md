# Day 1 — Explore the data like an engineer

**Time:** ~6 hours · **You need:** Primer 1–4 (load a table, one column, mean, value_counts, filtering, missing values, groupby).

How to spend the time: read section 1 (30 min), type and run the worked example (45 min), do your turn — this is the main work (2.5 hours), write your observations in notes (1 hour), then review the primer ideas you used and say each finding out loud (1 hour). Take breaks. Do not rush the notes: writing findings clearly is part of the job.

## 1. The idea

Today you build no model. Today you **explore** the data. Exploring means asking simple questions and answering them with code you already know.

Why explore first? Analogy from DevOps: before you change a production system, you look at the logs and metrics. You check what is normal. You check what looks wrong. ML is the same. A model built on data you do not understand will surprise you later.

Good exploration questions are simple:

- How much data do we have?
- How often does the thing happen? (Here: how often do customers churn?)
- Is data missing?
- Which groups churn more than others?

You already have every tool you need: `shape`, `.mean()`, `.value_counts()`, filtering with `df[...]`, `len()`, `isna().sum()`, and `groupby`. Today you combine them.

One new combination to learn. After filtering, you can take a column from the smaller table and compute its mean:

```python
many_tickets = df[df["support_tickets"] >= 3]
many_tickets["churned"].mean()
```

Step 1 makes a smaller table. Step 2 takes the `churned` column from that smaller table. The mean is the churn rate **inside that group only**. This is how you compare groups.

Also note the test `df["support_tickets"] == 0`. Two equals signs, `==`, means "is equal to". One equals sign, `=`, means "save into a variable". You know this from Python. We use it in filters now.

**Interview angle.** Interviewers ask: "How do you start an ML project?" A strong answer starts with data, not models: "First I explore the data. I check size, missing values, the target rate, and how the target changes across important groups." Today you practice exactly that.

## 2. Worked example

Question: do customers with many support tickets churn more?

Create `exercises/day01_worked.py`:

```python
import pandas as pd

df = pd.read_csv("data/churn.csv")
many_tickets = df[df["support_tickets"] >= 3]
no_tickets = df[df["support_tickets"] == 0]
print(len(many_tickets))
print(many_tickets["churned"].mean())
print(len(no_tickets))
print(no_tickets["churned"].mean())
```

Run it from inside `project/`:

```bash
python exercises/day01_worked.py
```

Exact output:

```text
600
0.4
1452
0.1721763085399449
```

Line by line:

- `many_tickets = df[df["support_tickets"] >= 3]` — filter from Primer 3. Customers with 3 or more tickets.
- `print(len(many_tickets))` — 600 such customers.
- `print(many_tickets["churned"].mean())` — churn rate inside this group: `0.4`, which is 40.0%.
- `no_tickets = df[df["support_tickets"] == 0]` — customers with zero tickets.
- `print(len(no_tickets))` — 1,452 such customers.
- `print(no_tickets["churned"].mean())` — churn rate `0.1721763085399449`, about 17.2%.

Finding: customers with many tickets churn at 40.0%. Customers with no tickets churn at about 17.2%. Support tickets look connected to churn.

Careful with words. This does **not** prove tickets cause churn. Maybe unhappy customers open tickets and also leave. For prediction, "connected" is enough. For business decisions, cause matters. Keep the two ideas separate.

## 3. Your turn

Create `exercises/day01.py`. Write the code yourself. Run the file after each step. Then write your findings in `notes/day01-observations.md`.

1. Load the data. Print `df.shape`. Print the overall churn rate: mean of `churned`.
2. Print missing values per column with `df.isna().sum()`.
3. New vs old customers. Filter `tenure_months < 12` (new customers, less than one year). Print the group size with `len()` and its churn rate. Then filter `tenure_months >= 48` (4 years or more). Print size and churn rate.
4. Late payments. Filter `late_payments >= 1`. Print size and churn rate. Then filter `late_payments == 0`. Print size and churn rate.
5. Print churn rate per `contract_type` with `groupby`. You did this in Primer 4. Do it again from memory.
6. Now write `notes/day01-observations.md`. Write 5 to 8 short sentences. One sentence per finding. Include the numbers. Example style: "Customers with 3+ support tickets churn at 40.0%, vs 17.2% with no tickets."
7. In the same notes file, write one line: which 2 or 3 columns look most connected to churn? Why do you think so?

## 4. Check yourself

Your output must contain:

- Shape `(5000, 8)` and overall churn rate `0.2496` (24.96%).
- Missing values: `0` for every column.
- New customers (`tenure_months < 12`): 770 customers, churn rate about `0.4065` (40.6%).
- Old customers (`tenure_months >= 48`): 1,722 customers, churn rate about `0.1376` (13.8%).
- Late at least once (`late_payments >= 1`): 2,244 customers, churn rate about `0.3075` (30.7%).
- Never late (`late_payments == 0`): 2,756 customers, churn rate about `0.2025` (20.2%).
- Churn by contract: `month_to_month` about `0.3250` (32.5%), `one_year` about `0.1917` (19.2%), `two_year` about `0.0849` (8.5%).

Your notes should say, in your own words: new customers churn much more than old customers; late payment is connected to higher churn; month-to-month contracts churn the most.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Each group in steps 3 and 4 follows the worked example pattern: filter into a variable, then print `len(group)` and `group["churned"].mean()`. For step 3, the first filter is `df[df["tenure_months"] < 12]`.

</details>

Still stuck? Read the solution for Day 1 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"I start by exploring the data: 5,000 customers, no missing values, 24.96% churn overall, and churn is much higher for new customers, month-to-month contracts, and customers with many support tickets."

## Done when

- [ ] `exercises/day01.py` runs and prints the values in section 4.
- [ ] `notes/day01-observations.md` has 5–8 findings with numbers.
- [ ] You can name the 2–3 columns most connected to churn, and say why.
- [ ] You can explain "connected is not the same as cause" in one sentence.
