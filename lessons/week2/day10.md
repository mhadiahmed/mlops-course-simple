# Day 10: Project Structure and Config — From Scripts to Modules

**Time:** ~6 hours · **You need:** Days 8–9, Week 1 pipeline code

## 1. The idea

Until now, your code lives in exercise scripts.
Each script repeats the same parts: load data, split, preprocess, train, evaluate.
Repetition is dangerous.
You fix a bug in one script and forget the other script.
Today you move the real code into modules.
The exercise scripts stay as learning files.
The platform code becomes a small package.

### New words

- A **module** is one Python file with code you can import.
  Example: `config.py` is a module.
- A **package** is a folder of modules.
  Your package is `src/churn_platform/`.
  The file `__init__.py` marks the folder as a package.
  Keep that file. It can be empty.
- **Import** means one file uses code from another file.
  Example: `from churn_platform.config import DATA_PATH`.
- **Refactor** means you change the structure of code, but not its behavior.
  Same input, same output, cleaner code.
  DevOps analogy: refactor is like moving shell commands from a wiki page
  into versioned scripts and roles.
  The work is the same. The structure is safer.
- **Config** is short for configuration.
  Config means settings: paths, seeds, feature names.
  Settings live in one place: `config.py`.
- **Hard-coded** means a value is written directly inside logic code.
  Example: `pd.read_csv("data/churn.csv")` inside five files.
  If the path changes, you must edit five files.
  With config, you edit one line.
- A **path** is the address of a file or folder.
  `data/churn.csv` is a relative path.
  **Relative** means "from the current folder".
  A relative path breaks when you run code from another folder.
  Today you build the data path from the project folder itself,
  so it works from any folder.

### The structure you build

```text
project/
  data/
    churn.csv
  exercises/          <- learning scripts (Days 8, 9, ...)
  notes/              <- your notes
  src/
    churn_platform/
      __init__.py
      config.py       <- settings: paths, seed, feature names
      data.py         <- load_data(), split_data()
      features.py     <- build_preprocessor()
      train.py        <- build_model(), train_model(), main()
      evaluate.py     <- evaluate_model()
  tests/              <- Day 14
```

Each module has one job.
DevOps analogy: one module, one responsibility, like one service or one role.
`config.py` knows settings and nothing else.
`data.py` knows how to load and split.
`train.py` knows how to build and train the model.
When something breaks, you know where to look.

The stub files already exist in `src/churn_platform/`.
A **stub** is a file with names and `TODO` comments, but no real code yet.
Today you fill the stubs.

### Paths with pathlib

`pathlib` is a Python library for paths.
`Path(__file__)` means "the path of this file".
`.resolve()` makes it a full path, starting from the root of the disk.
`.parents[2]` means "go up 2 folders".
For `src/churn_platform/config.py`:

- `parents[0]` is `churn_platform/`
- `parents[1]` is `src/`
- `parents[2]` is `project/`

So `PROJECT_ROOT = Path(__file__).resolve().parents[2]`.
Then `DATA_PATH = PROJECT_ROOT / "data" / "churn.csv"`.
The `/` operator joins path parts.
This path is correct no matter where you run the code from.

### The __main__ idea

Every Python file has a name variable: `__name__`.
When you run a file directly, `__name__` is `"__main__"`.
When another file imports it, `__name__` is the module name.
So this code:

```python
if __name__ == "__main__":
    main()
```

means: "run `main()` only when this file is run directly".
Importing the file does not train a model.
This is important for tests (Day 14) and for other scripts that import your code.

To run a module directly, you use `-m`:

```bash
PYTHONPATH=src python -m churn_platform.train
```

`PYTHONPATH` is an environment variable.
It tells Python where to look for packages.
`PYTHONPATH=src` means "also look inside the `src/` folder".
So Python finds `src/churn_platform/`.
`-m churn_platform.train` means "run the `train` module as main".

## 2. Worked example

Save this code as `project/exercises/day10_worked_example.py`.
Run it from the `project/` folder:

```bash
python exercises/day10_worked_example.py
```

```python
from pathlib import Path


def main():
    here = Path(__file__).resolve()
    project_root = here.parents[1]
    data_path = project_root / "data" / "churn.csv"
    print("This file:", here.name)
    print("Project folder:", project_root.name)
    print("Data file exists:", data_path.exists())
    print("Running as main:", __name__ == "__main__")


if __name__ == "__main__":
    main()
```

Exact output:

```text
This file: day10_worked_example.py
Project folder: project
Data file exists: True
Running as main: True
```

Line by line:

- `Path(__file__).resolve()` is the full path of this file.
- This file is in `project/exercises/`.
  So `parents[1]` is `project/`.
  Count: `parents[0]` is `exercises/`, `parents[1]` is `project/`.
- In `config.py` the file is one folder deeper,
  so you will use `parents[2]` there.
  Always count from the file itself.
- `project_root / "data" / "churn.csv"` builds the data path.
- `.name` gives only the last part of a path, for example `project`.
- `.exists()` returns `True` if the file is there.
- `__name__ == "__main__"` is `True` because you ran the file directly.
- The `if __name__ == "__main__":` guard calls `main()`.

Now run the same file from the folder above `project/`:

```bash
cd ..
python project/exercises/day10_worked_example.py
cd project
```

The output is the same.
The path does not depend on your current folder.
That is the point.

## 3. Your turn

Work from the `project/` folder.
You fill five stub files, one at a time.
Run a small check after each file.
Do not copy a full solution. Write each file from the specification.
A **specification** is an exact description of what the code must do.

### Step 1: config.py

Open `src/churn_platform/config.py`.
It must define exactly these names:

- `PROJECT_ROOT`: `Path(__file__).resolve().parents[2]`
- `DATA_PATH`: `PROJECT_ROOT / "data" / "churn.csv"`
- `RANDOM_STATE = 42`
- `IDENTIFIER = "customer_id"`
- `LABEL = "churned"`
- `NUMERIC_FEATURES`: the list of 5 numeric feature names from Day 9
- `CATEGORICAL_FEATURES = ["contract_type"]`
- `FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES`

Check it:

```bash
PYTHONPATH=src python -c "from churn_platform.config import DATA_PATH; print(DATA_PATH.name)"
```

Expected output: `churn.csv`

### Step 2: data.py

Open `src/churn_platform/data.py`.
Write two functions:

- `load_data(path=DATA_PATH)`: read the CSV with `pd.read_csv(path)` and return the DataFrame.
- `split_data(df)`: make `X = df[FEATURES]` and `y = df[LABEL]`.
  Split 60/20/20, stratified, with `RANDOM_STATE`, as in Week 1.
  Return in this exact order:
  `X_train, X_val, X_test, y_train, y_val, y_test`.

Import the settings from `churn_platform.config`.
No hard-coded column names or seed numbers in this file.
Check it:

```bash
PYTHONPATH=src python -c "from churn_platform.data import load_data, split_data; df = load_data(); print(df.shape); print(len(split_data(df)[0]))"
```

Expected output:

```text
(5000, 8)
3000
```

### Step 3: features.py

Open `src/churn_platform/features.py`.
Write one function:

- `build_preprocessor()`: return the `ColumnTransformer` from Week 1.
  Numeric features get `StandardScaler()`.
  Categorical features get `OneHotEncoder(handle_unknown="ignore")`.
  Use the feature lists from `config.py`.

### Step 4: evaluate.py

Open `src/churn_platform/evaluate.py`.
Write one function:

- `evaluate_model(model, X, y)`: return a dictionary with five keys:
  `accuracy`, `precision`, `recall`, `f1`, `roc_auc`.
  Use predictions for the first four.
  Use `predict_proba(X)[:, 1]` for `roc_auc`.
  For precision, use `zero_division=0`.
  This means: if the model predicts no churn at all, precision is 0, not an error.

### Step 5: train.py

Open `src/churn_platform/train.py`.
Write three functions:

- `build_model()`: return a `Pipeline` with two steps.
  Step `"preprocess"` is `build_preprocessor()`.
  Step `"model"` is `LogisticRegression(max_iter=1000)`.
  Logistic regression is the chosen model from Day 9.
- `train_model(X_train, y_train)`: build the model, fit it, return it.
- `main()`: load data, split, train, evaluate on validation.
  Print these lines, with the numbers filled in:
  `Rows: ...`, `Train rows: ...`, `Validation rows: ...`, `Test rows: ...`,
  then one line per metric: `Validation accuracy: 0.793` and so on.
  Print metrics with 3 decimal places, for example `f"{value:.3f}"`.

Add the main guard at the end of the file:

```python
if __name__ == "__main__":
    main()
```

Run it:

```bash
PYTHONPATH=src python -m churn_platform.train
```

### Step 6: Prove the path works from another folder

```bash
cd ..
PYTHONPATH=project/src python -m churn_platform.train
cd project
```

The output must be the same.
The data path comes from `config.py`, not from your current folder.

### Step 7: Write your notes

Create `project/notes/day10.md`.
Answer in short sentences:

1. Why is repeated code in many scripts dangerous?
2. What is the job of each of the five modules?
3. Why is `DATA_PATH` built from `__file__`?
4. What does `if __name__ == "__main__":` do?
5. What does `PYTHONPATH=src` do?

## 4. Check yourself

`PYTHONPATH=src python -m churn_platform.train` must print exactly:

```text
Rows: 5000
Train rows: 3000
Validation rows: 1000
Test rows: 1000
Validation accuracy: 0.793
Validation precision: 0.664
Validation recall: 0.348
Validation f1: 0.457
Validation roc_auc: 0.773
```

These are the Week 1 and Day 9 logistic regression numbers.
Same numbers after the refactor means the refactor changed structure, not behavior.
If the numbers are different, you changed behavior.
Check the split, the seed, and the feature lists first.

Also check: importing must not train a model.
This command must print only `import ok`, with no training output:

```bash
PYTHONPATH=src python -c "import churn_platform.train; print('import ok')"
```

Also run the week checks from the `project/` folder:

```bash
python checks/run_checks.py --week 2
```

## 5. Hint

<details>
<summary>Hint for data.py and train.py (open only if you are stuck)</summary>

Imports in `data.py` look like this:

```python
import pandas as pd
from sklearn.model_selection import train_test_split

from churn_platform.config import DATA_PATH, FEATURES, LABEL, RANDOM_STATE
```

In `split_data`, first split off 40% (`test_size=0.4`), then split that part in half
(`test_size=0.5`). Use `stratify=` and `random_state=RANDOM_STATE` in both calls.
In `main()`, loop over the metrics dictionary:

```python
for name, value in metrics.items():
    print(f"Validation {name}: {value:.3f}")
```

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 10).

## 6. Say it simply

"I refactored the training code into a package with one module per job and all settings in config.py, so paths and seeds are defined once and the same code can be imported, tested, and run as a module."

## Done when

- [ ] All five modules in `src/churn_platform/` are filled, with no `TODO` left.
- [ ] `PYTHONPATH=src python -m churn_platform.train` prints the exact output in section 4.
- [ ] The same command works from the folder above `project/`.
- [ ] Importing `churn_platform.train` prints no training output.
- [ ] No file except `config.py` contains the data path, the seed, or feature names.
- [ ] `notes/day10.md` answers the five questions.
- [ ] You ran `python checks/run_checks.py --week 2`.
