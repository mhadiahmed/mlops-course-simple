# Day 3 — Train, validation, and test: hiding data on purpose

**Time:** ~6 hours · **You need:** Day 2 (features, label, `X`, `y`) and Primer 4 (random seed).

How to spend the time: read section 1 (1 hour), type and run the worked example (1 hour), do your turn (1.5 hours), write the "why hide data" explanation in notes (45 min), then review Primer 4 seed idea and Day 2 definitions (1.5 hours, with breaks).

## 1. The idea

A model **learns** from examples. Then we must check: did it learn real patterns, or did it only memorize the examples?

Analogy: a student prepares for an exam. If the exam questions are exactly the practice questions, a good score proves little. The student may have memorized answers. A fair exam uses **new questions** the student has never seen.

ML works the same way. We split our 5,000 customers into three groups:

1. **Train set** — the model learns from these customers. Like practice questions.
2. **Validation set** — we check the model on these customers while we develop. We use it to compare models and make choices. Like a mock exam.
3. **Test set** — final check, used once at the end. Like the real exam. We do not look at it during development. If we keep checking the test set and changing the model, the test set slowly becomes practice questions too.

Our split is 60% / 20% / 20%:

- Train: 3,000 customers.
- Validation: 1,000 customers.
- Test: 1,000 customers.

Important: the model must never learn from validation or test customers. And when we check the model on validation customers, we compare its predictions with their true labels. The labels exist in our file, but the model does not see them during learning. Hiding data is not waste. Hiding data is how we get an honest score.

### The tool: train_test_split

**scikit-learn** is the main ML library we will use. Its short name in code is `sklearn`. It gives us models and tools like splitting.

The splitting tool is `train_test_split`. We call it **twice**:

- First call: split all 5,000 customers into train (60%) and "rest" (40%, which is 2,000 customers). In code, `test_size=0.4` means "put 40% in the second part".
- Second call: split the rest in half. `test_size=0.5` means half of 2,000 = 1,000 validation and 1,000 test.

`train_test_split` shuffles the rows randomly before splitting, like shuffling cards. Two settings control this:

- `stratify=y` — keep the churn rate almost the same in every part. **Stratify** means: split so each part has the same mix as the whole. Our churn rate is 24.96%. With `stratify`, train, validation, and test each have about 25% churners. Without it, one part could get unlucky and have, say, 20% churners. Then scores would not be comparable.
- `random_state=42` — the seed for the shuffle. This is the seed idea from Primer 4. Same seed, same shuffle, same split, every run. Your results are reproducible. In scikit-learn the seed setting is called `random_state`. Different library, same idea.

`train_test_split` returns 4 things, in this order: `X` part 1, `X` part 2, `y` part 1, `y` part 2. We unpack them into 4 variables, like normal Python.

Note: `X` and `y` are split together. Row 0 of `X_train` and row 0 of `y_train` are still the same customer. The tool keeps them matched. If it did not, labels would attach to wrong customers and everything would break.

## 2. Worked example

Create `exercises/day03_worked.py`. The first lines are Day 2 code. Type them again — repetition builds memory.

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
print(X_train.shape)
print(X_val.shape)
print(X_test.shape)
print(y_train.mean())
print(y_val.mean())
print(y_test.mean())
```

Run it from inside `project/`:

```bash
python exercises/day03_worked.py
```

Exact output:

```text
(3000, 6)
(1000, 6)
(1000, 6)
0.24966666666666668
0.25
0.249
```

Line by line:

- `from sklearn.model_selection import train_test_split` — import the splitting tool from scikit-learn.
- `X = df[feature_columns]`, `y = df["churned"]` — Day 2 code. Features and label.
- First `train_test_split(X, y, test_size=0.4, stratify=y, random_state=42)` — 40% goes to the second part. So `X_train` gets 60% (3,000 rows) and `X_rest` gets 40% (2,000 rows). `y_train` and `y_rest` match them.
- Second `train_test_split(X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42)` — split the rest in half. `X_val` gets 1,000 rows, `X_test` gets 1,000 rows. Note `stratify=y_rest` here, because we are splitting the rest, not the full data.
- Shapes confirm: `(3000, 6)`, `(1000, 6)`, `(1000, 6)`. Every part still has 6 feature columns.
- `y_train.mean()` is about `0.2497`, `y_val.mean()` is `0.25`, `y_test.mean()` is `0.249`. All three churn rates are about 25%. That is `stratify` doing its job.

Run the file again. Same output. That is `random_state=42` doing its job.

From now on, **every lesson starts with this same split code**. Same seed, same customers in each part. This makes all our scores comparable across days.

## 3. Your turn

Create `exercises/day03.py`. Write the code yourself. Run the file after each step.

1. Write the load, `X`, `y`, and two-split code from the worked example, from memory as much as you can.
2. Print the size of each label part: `len(y_train)`, `len(y_val)`, `len(y_test)` in one print.
3. Print `y_train.value_counts()`, then `y_val.value_counts()`, then `y_test.value_counts()`. These count stayed (0) vs churned (1) in each part.
4. Create `notes/day03-split.md`. Write: why do we hide validation and test data from the model? What does `stratify` protect against? What does `random_state` protect against?

## 4. Check yourself

Your output must contain:

- Sizes: `3000 1000 1000`.
- Train labels: `0` appears 2,251 times, `1` appears 749 times.
- Validation labels: `0` appears 750 times, `1` appears 250 times.
- Test labels: `0` appears 751 times, `1` appears 249 times.

Check the math: 749 + 250 + 249 = 1,248 total churners. That matches Primer 2. And each part is about 25% churners. Stratify worked.

## 5. Hint

<details>
<summary>Click for a hint</summary>

Step 2 is `print(len(y_train), len(y_val), len(y_test))`. For step 3, `value_counts()` is the Primer 2 tool, used on each `y` part.

</details>

Still stuck? Read the solution for Day 3 in [../../solutions/answers.md](../../solutions/answers.md). Then close it and write the code again from memory.

## 6. Say it simply

"We split data into train, validation, and test sets so the model is scored on customers it never learned from — 3,000/1,000/1,000 here, with `stratify` keeping the churn rate equal and `random_state` making the split reproducible."

## Done when

- [ ] `exercises/day03.py` runs and prints `3000 1000 1000` and the label counts in section 4.
- [ ] `notes/day03-split.md` explains hiding data, `stratify`, and `random_state` in your own words.
- [ ] You can write the two-split code from memory. You will type it many times this month.
