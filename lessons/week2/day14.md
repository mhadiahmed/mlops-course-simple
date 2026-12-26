# Day 14: Tests with pytest — and Week 2 Review

**Time:** ~6 hours · **You need:** Days 10–13 (modules, validation, tracking, registry)

## 1. The idea

You built a small platform this week.
Modules, validation, tracking, registry.
Today you protect it with tests.
Next week you will change this code.
Tests tell you immediately if a change breaks something.

### New words

- A **test** is code that checks other code.
  A test runs a function with known input.
  It checks that the output is what you expect.
- **pytest** is the standard Python test tool.
  It finds your tests, runs them, and reports pass or fail.
- **Assert** means "state that this must be true".
  `assert 2 + 2 == 4` passes silently.
  `assert 2 + 2 == 5` fails with an error.
  Tests are mostly asserts.
- A test **passes** when all its asserts are true.
  A test **fails** when an assert is false or an error happens.
- A **smoke test** is a quick, basic test.
  It checks that the main path works at all.
  It does not check every detail.
  DevOps analogy: a smoke test is like a health check after deployment.
  "Does it start? Does it answer?" Nothing deeper.

### How pytest finds tests

pytest uses naming rules:

- Test files are named `test_*.py`, for example `test_data_validation.py`.
- Test functions are named `test_*`, for example `test_valid_data_passes`.
- Test files live in the `tests/` folder.

You run all tests with:

```bash
python -m pytest tests -v
```

`-v` means verbose: print each test name and its result.
**Verbose** means "with more detail".

One problem: your package is in `src/`.
Tests import `churn_platform`.
Python must find `src/` on its search path.
On Day 10 you used `PYTHONPATH=src` for this.
For tests, there is a cleaner way: `tests/conftest.py`.
`conftest.py` is a special pytest file.
pytest runs it before the tests in that folder.
You will put three lines in it that add `src/` to the search path.
Then plain `python -m pytest tests -v` works.

### What to test today

Two groups:

1. **Validation tests** (Day 11 code).
   Good data passes.
   Bad data raises `ValueError`.
   To check "this code raises an error", pytest gives you `pytest.raises`.
   You write:

   ```python
   with pytest.raises(ValueError, match="Missing columns"):
       validate_data(df)
   ```

   This test passes only if `validate_data(df)` raises `ValueError`
   and the message contains `Missing columns`.
   `match=` checks part of the message text.

2. **Training smoke test** (Day 10 code).
   Train on a small sample of 600 rows.
   Check that predictions exist, have the right count,
   and are only 0 or 1.
   Check that probabilities are between 0 and 1.
   Small sample means fast test.
   Fast tests get run. Slow tests get skipped by humans.
   Keep the whole test suite under a few seconds.

What not to test today: exact metric values.
Metrics change when data or settings change on purpose.
A test that asserts `accuracy == 0.793` breaks on every good change.
Test behavior and contracts, not exact numbers.
Behavior means: what the code does, for example "bad data raises".
Contract means: the rules from Day 11.

DevOps analogy: tests are your CI gate for code,
like validation is your gate for data.
Bad code does not pass. Bad data does not pass.

## 2. Worked example

Save this code as `project/tests/test_day14_example.py`.
Run it from the `project/` folder:

```bash
python -m pytest tests/test_day14_example.py -v
```

```python
def churn_rate(churned, total):
    return churned / total


def test_churn_rate_quarter():
    assert churn_rate(25, 100) == 0.25


def test_churn_rate_zero():
    assert churn_rate(0, 100) == 0.0
```

Expected output (your platform line and time will differ):

```text
tests/test_day14_example.py::test_churn_rate_quarter PASSED
tests/test_day14_example.py::test_churn_rate_zero PASSED
2 passed
```

Line by line:

- `churn_rate` is a tiny function: churned customers divided by total customers.
- `test_churn_rate_quarter` is a test function. The name starts with `test_`.
- Inside, `assert churn_rate(25, 100) == 0.25`.
  25 of 100 is a quarter, 0.25. The assert is true. The test passes.
- `test_churn_rate_zero` checks the zero case.
  Zero churned customers means rate 0.0.
- pytest found both tests by name, ran them, and printed `2 passed`.

Now break it on purpose.
Change `0.25` to `0.5` and run again.
One test fails. pytest shows the line and the real value.
Change it back to `0.25`. Run again. Green again.
You must see a red test once, so you trust the green tests later.
**Red** means failing. **Green** means passing.

## 3. Your turn

Work from the `project/` folder.

### Step 1: conftest.py

Create `project/tests/conftest.py`:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
```

Line by line, quickly:

- `Path(__file__).resolve().parents[1]` is the `project/` folder.
  Count: `parents[0]` is `tests/`, `parents[1]` is `project/`.
- `/ "src"` gives `project/src`.
- `sys.path` is the list of folders where Python looks for imports.
  `insert(0, ...)` adds `src/` at the front of the list.
- Now `import churn_platform` works in tests, with no `PYTHONPATH`.

### Step 2: Validation tests

Create `project/tests/test_data_validation.py`.
Start from this skeleton.
You write the `TODO` test bodies.

```python
import pandas as pd
import pytest

from churn_platform.data import validate_data


def make_valid_df():
    return pd.DataFrame({
        "customer_id": ["C1", "C2", "C3"],
        "tenure_months": [12, 24, 6],
        "monthly_charges": [50.0, 70.0, 90.0],
        "support_tickets": [1, 0, 3],
        "late_payments": [0, 1, 2],
        "usage_hours": [40.0, 55.0, 20.0],
        "contract_type": ["one_year", "two_year", "month_to_month"],
        "churned": [0, 0, 1],
    })


def test_valid_data_passes():
    assert False, "TODO: assert validate_data(make_valid_df()) is True"


def test_missing_column_fails():
    assert False, "TODO: drop tenure_months, expect Missing columns"


def test_bad_label_fails():
    assert False, "TODO: churned=2, expect Unknown churned values"


def test_negative_tenure_fails():
    assert False, "TODO: tenure=-5, expect tenure_months message"


def test_unknown_contract_fails():
    assert False, "TODO: contract=weekly, expect Unknown contract_type"
```

Notes:

- `make_valid_df()` builds a tiny valid DataFrame by hand.
  Tests use tiny data. They do not need the full 5,000 rows.
- Each bad-data test starts from `make_valid_df()`,
  breaks one thing, and expects one error.
  One fault per test. If a test fails, you know exactly why.
- Use the `pytest.raises` pattern from section 1.
- Each test starts with `assert False` and a TODO message.
  An unfinished test fails on purpose. Replace that line with your real test code.

Run only this file first:

```bash
python -m pytest tests/test_data_validation.py -v
```

Expected: `5 passed`.

### Step 3: Training smoke test

Create `project/tests/test_training_smoke.py`.
Start from this skeleton.
You write the `TODO` asserts.

```python
from churn_platform.data import load_data, split_data
from churn_platform.train import train_model


def train_small_model():
    df = load_data().sample(n=600, random_state=42)
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)
    model = train_model(X_train, y_train)
    return model, X_val


def test_training_smoke_predictions():
    model, X_val = train_small_model()
    predictions = model.predict(X_val)
    # TODO: assert the count is 120.
    # TODO: assert the set of predictions is inside {0, 1}.


def test_training_smoke_probabilities():
    model, X_val = train_small_model()
    probabilities = model.predict_proba(X_val)[:, 1]
    # TODO: assert the count is 120.
    # TODO: assert min is >= 0.0 and max is <= 1.0.
```

Notes:

- `.sample(n=600, random_state=42)` takes 600 random rows, with a seed.
  The seed makes the sample the same every run.
- 600 rows split 60/20/20 gives 360 train, 120 validation, 120 test.
  That is why the expected count is 120.
- `set(predictions) <= {0, 1}` means:
  every prediction value is inside the set `{0, 1}`.
  The `<=` sign for sets means "is a part of".
- `probabilities.min()` and `.max()` give the smallest and largest values.

Run only this file:

```bash
python -m pytest tests/test_training_smoke.py -v
```

Expected: `2 passed`.

### Step 4: Run everything

```bash
python -m pytest tests -v
```

This runs the worked example (2 tests), validation (5 tests),
and smoke tests (2 tests).
First delete the starter placeholder test, it has done its job:

```bash
rm tests/test_placeholder.py
```

Expected: `9 passed`.
The run takes a few seconds. That is fine.

Then run the week checks:

```bash
python checks/run_checks.py --week 2
```

### Step 5: Week 2 review

Create `project/notes/week2_review.md`.
This is your checkpoint summary.
Write short answers. Use your day notes.

1. Day 8: What are leakage, overfitting, and underfitting?
   Give the leaked score and the dummy recall as examples.
2. Day 9: Logistic regression vs random forest.
   Which won, on which metric, with which numbers?
3. Day 10: Name the five modules and the job of each.
4. Day 11: What does your data contract check? What happens with bad data?
5. Day 12: What four things make training reproducible?
   What does MLflow tracking save?
6. Day 13: What is a model version, the champion alias, promotion, rollback?
7. Day 14: What do your 9 tests protect?
8. One honest sentence: what is still weak or missing in this platform?

### Step 6: Checkpoint

Week 2 ends with a checkpoint.
Read the checkpoint instructions in
[../../CHECKPOINTS.md](../../CHECKPOINTS.md) and follow them.
In general, be ready to submit:

- `exercises/day08_leakage.py` and `exercises/day09_random_forest.py`
- the five modules in `src/churn_platform/`
- `exercises/day11_bad_data.py`, `exercises/day12_track_training.py`,
  `exercises/day13_register_model.py`, `exercises/day13_rollback.py`
- the tests in `tests/`, with `9 passed` output
- `notes/week2_review.md` and your day notes
- the MLflow run IDs and the champion version from Days 12–13

Do not submit the `mlruns/` folder unless the checkpoint asks for it.
It is local state, like a local database.
Your code can recreate it.

## 4. Check yourself

- `python -m pytest tests/test_day14_example.py -v` → `2 passed`
- `python -m pytest tests/test_data_validation.py -v` → `5 passed`
- `python -m pytest tests/test_training_smoke.py -v` → `2 passed`
- `python -m pytest tests -v` → `9 passed`
- `python checks/run_checks.py --week 2` → run it and fix anything it reports.

Test names in the full run:

```text
test_valid_data_passes
test_missing_column_fails
test_bad_label_fails
test_negative_tenure_fails
test_unknown_contract_fails
test_churn_rate_quarter
test_churn_rate_zero
test_training_smoke_predictions
test_training_smoke_probabilities
```

If a validation test fails with "DID NOT RAISE",
your `validate_data` did not raise for that fault.
Go back to Day 11 and check that check.
**DID NOT RAISE** is pytest language for "the expected error never happened".
If imports fail with `ModuleNotFoundError: churn_platform`,
check `tests/conftest.py` and that you run pytest from `project/`.

Final platform check, one command each:

```bash
PYTHONPATH=src python -m churn_platform.train
PYTHONPATH=src python exercises/day11_bad_data.py
```

Training still prints validation ROC-AUC 0.773.
Bad data still stops loudly.
Tests green, model unchanged, contract enforced.
Week 2 is done.

## 5. Hint

<details>
<summary>Hint for the test bodies (open only if you are stuck)</summary>

One validation test, in full:

```python
def test_bad_label_fails():
    df = make_valid_df()
    df.loc[0, "churned"] = 2
    with pytest.raises(ValueError, match="Unknown churned values"):
        validate_data(df)
```

The other three bad-data tests have the same shape.
Change the broken value and the `match=` text.
Smoke test asserts:

```python
assert len(predictions) == 120
assert set(predictions) <= {0, 1}
assert len(probabilities) == 120
assert probabilities.min() >= 0.0
assert probabilities.max() <= 1.0
```

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 14).

## 6. Say it simply

"I protect the platform with pytest: validation tests prove bad data raises a clear error, and a training smoke test proves the model trains and predicts valid labels and probabilities on a small sample."

## Done when

- [ ] `tests/conftest.py` makes `churn_platform` importable in tests.
- [ ] `tests/test_data_validation.py` has 5 passing tests.
- [ ] `tests/test_training_smoke.py` has 2 passing tests.
- [ ] `python -m pytest tests -v` shows `9 passed`.
- [ ] You saw one red test on purpose and made it green again.
- [ ] `notes/week2_review.md` answers the eight review questions.
- [ ] You read [../../CHECKPOINTS.md](../../CHECKPOINTS.md) and prepared the Day 14 checkpoint.
- [ ] You ran `python checks/run_checks.py --week 2`.
