# Day 12: Reproducibility and MLflow Tracking

**Time:** ~6 hours · **You need:** Days 10–11 (modules, config, validation), Day 9 (two models)

## 1. The idea

Today has two parts.
Part 1: **reproducibility**.
Part 2: **experiment tracking** with MLflow.

### Part 1: Reproducibility

**Reproducibility** means: same data, same code, same settings → same result.
If you train today and again next week, you get the same model and the same metrics.
If the result changes, you can find what changed.

Four things control your result:

1. **Data.** The same `churn.csv`. Validation (Day 11) checks its shape.
2. **Code.** Your modules in `src/churn_platform/`.
3. **Seeds.** `RANDOM_STATE = 42` in `config.py`.
   The split uses it. The random forest uses it.
   Random parts become repeatable.
4. **Library versions.** pandas, scikit-learn, and NumPy change over time.
   A new version can change a result in a small digit, or break your code.
   **Version** means the release number of a library, for example `pandas 2.2.0`.

To control versions, you write a `requirements.txt` file.
It lists libraries with exact versions.
**Pin** means write the exact version, for example `pandas==2.2.0`.
The `==` means "exactly this version, no other".
DevOps analogy: `requirements.txt` is like a lock file or a pinned container image tag.
`latest` is not a version. `==2.2.0` is a version.

Reproducibility rule for this project:
every random step gets `random_state=RANDOM_STATE` from config.
No seed numbers written inside logic code.
One seed, one place.

### Part 2: Experiment tracking

You trained logistic regression and a random forest.
You compared metrics from terminal output.
Terminal output disappears.
Next week you will not remember which settings gave ROC-AUC 0.773.
**Experiment tracking** means saving every training run:
its settings, its metrics, and its files.
Then you can compare runs and repeat a run.

**MLflow** is a tool for experiment tracking.
It also has a model registry. That is Day 13.
Today you use tracking only.
MLflow runs locally on your Mac. No account. No cloud. No cost.

New words:

- An **experiment** is a group of related runs.
  Your experiment is named `churn`.
- A **run** is one training execution inside an experiment.
  One run = one model, one set of settings, one set of metrics.
- A **parameter** is a setting of the run.
  Examples: `model_type`, `random_state`, `train_rows`.
  Parameters are inputs. You choose them before training.
- A **metric** is a measured result of the run.
  Examples: `validation_accuracy`, `validation_roc_auc`.
  Metrics are outputs. You measure them after training.
- An **artifact** is a file saved with the run.
  Examples: a metrics text file, a plot, the model itself.
- The **tracking store** is the folder where MLflow saves runs.
  You will use a local file store: the folder `mlruns/` in `project/`.
  **Local file store** means plain files on your disk.
  No database server. Good for 8 GB RAM.
- The **UI** is the web page where you see runs.
  UI means user interface.
  You start it only when you want to look at runs.
  You stop it with `Ctrl+C` when you finish.
  This saves RAM on your MacBook Air.

DevOps analogy: tracking is like build history in CI.
Each build records the commit, the settings, and the test results.
An MLflow run records the model settings and the metrics.
Without build history, you cannot answer "which build is in production?".
Without tracking, you cannot answer "which run made this model?".

### Install MLflow (commands for today)

MLflow is not installed yet.
The course gives you `project/requirements-tracking.txt`.
It contains MLflow with a pinned version.
Run this from the `project/` folder, one time:

```bash
python -m pip install -r requirements-tracking.txt
```

`-r` means "read the list from this file".
The install can take a few minutes. That is normal.
Check the install:

```bash
python -c "import mlflow; print(mlflow.__version__)"
```

It prints the MLflow version number.
If you see an error, stop and fix the install first.
Do not continue with a broken install.

## 2. Worked example

First, a small reproducibility script. This one needs no MLflow.
Save it as `project/exercises/day12_versions.py`:

```python
import platform

import numpy
import pandas
import sklearn

print("Python:", platform.python_version())
print("NumPy:", numpy.__version__)
print("pandas:", pandas.__version__)
print("scikit-learn:", sklearn.__version__)
```

Run it from the `project/` folder:

```bash
python exercises/day12_versions.py
```

The output format is:

```text
Python: 3.12.x
NumPy: x.x.x
pandas: x.x.x
scikit-learn: x.x.x
```

Your numbers will be your installed versions.
They will not match the `x` placeholders.
That is correct. The point is to see and record your versions.

Line by line:

- `platform` is a built-in Python library. It knows about your system.
- `platform.python_version()` gives your Python version.
- `numpy.__version__` gives the NumPy version. Same idea for pandas and sklearn.
- These four versions, plus the seed and the data, define your result.

Now a tiny MLflow example.
Save it as `project/exercises/day12_worked_example.py`.
Run it only after the MLflow install above:

```bash
python exercises/day12_worked_example.py
```

```python
import mlflow

mlflow.set_tracking_uri("file:./mlruns")
mlflow.set_experiment("churn-worked-example")

with mlflow.start_run(run_name="tiny-example"):
    mlflow.log_param("model_type", "example")
    mlflow.log_metric("accuracy", 0.793)
    print("Run ID:", mlflow.active_run().info.run_id)
```

Expected output: one line, `Run ID: ` followed by a long ID.
The ID is different every run. That is normal.
Every run gets a unique ID.

Line by line:

- `mlflow.set_tracking_uri("file:./mlruns")` says:
  save runs in the local folder `mlruns/`.
  A **URI** is an address. Here the address is a local folder.
- `mlflow.set_experiment("churn-worked-example")` chooses the experiment.
  MLflow creates it if it does not exist.
- `with mlflow.start_run(...)` starts a run.
  Code inside the `with` block belongs to this run.
  When the block ends, MLflow closes the run.
- `mlflow.log_param("model_type", "example")` saves a parameter.
  **Log** here means "record" or "save".
- `mlflow.log_metric("accuracy", 0.793)` saves a metric.
- `mlflow.active_run().info.run_id` is the ID of the current run.

After this run, look inside `project/mlruns/`.
MLflow created folders and files there.
Do not edit them by hand. MLflow owns that folder.

## 3. Your turn

Work from the `project/` folder for all commands.

### Step 1: Pin your library versions

Run `python exercises/day12_versions.py` from the worked example.
Then create `project/requirements.txt` with your exact versions:

```text
numpy==<your version>
pandas==<your version>
scikit-learn==<your version>
pytest==<your version>
```

Replace each `<your version>` with the number from your machine.
For pytest, run:

```bash
python -m pytest --version
```

Write the version number it prints.
Do not copy version numbers from this lesson.
Pin the versions you really have.

### Step 2: Track both models

Create `project/exercises/day12_track_training.py`.
Start from this skeleton.
You write the `TODO` parts inside `track_run`.

```python
from pathlib import Path

import mlflow
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from churn_platform.config import RANDOM_STATE
from churn_platform.data import load_data, split_data
from churn_platform.evaluate import evaluate_model
from churn_platform.features import build_preprocessor
from churn_platform.train import train_model


def track_run(model, model_type, X_val, y_val, train_rows):
    metrics = evaluate_model(model, X_val, y_val)
    with mlflow.start_run(run_name=model_type):
        # TODO 1: log parameters: model_type, random_state, train_rows.
        # TODO 2: log each metric with the name f"validation_{name}".
        # TODO 3: write metrics to day12_metrics.txt and log it as an artifact.
        print(model_type, "run ID:", mlflow.active_run().info.run_id)
    for name, value in metrics.items():
        print(f"{model_type} validation {name}: {value:.3f}")
    return metrics


def main():
    mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("churn")
    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    logistic = train_model(X_train, y_train)
    track_run(logistic, "logistic-regression", X_val, y_val, len(X_train))

    forest = Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    forest.fit(X_train, y_train)
    track_run(forest, "random-forest", X_val, y_val, len(X_train))


if __name__ == "__main__":
    main()
```

Hints for the TODO parts:

- TODO 1: three calls to `mlflow.log_param(name, value)`.
- TODO 2: loop over `metrics.items()`.
  Call `mlflow.log_metric(f"validation_{name}", value)`.
- TODO 3: build the report text, write it, log it:

```python
report = Path("day12_metrics.txt")
report.write_text(
    "\n".join(f"{name}: {value:.3f}" for name, value in metrics.items())
)
mlflow.log_artifact(str(report))
```

`"\n".join(...)` joins lines with newline characters.
`write_text` writes text to a file.
`log_artifact` copies the file into the run.

Run it:

```bash
PYTHONPATH=src python exercises/day12_track_training.py
```

### Step 3: Look at the runs in the UI

Start the UI from the `project/` folder:

```bash
mlflow ui --backend-store-uri file:./mlruns --port 5000
```

Open this address in your browser: `http://127.0.0.1:5000`
`127.0.0.1` means "this computer".
Open the `churn` experiment.
You must see two runs: `logistic-regression` and `random-forest`.
Click each run. Check parameters, metrics, and the artifact file.
Compare `validation_roc_auc` for the two runs.

When you finish looking, stop the UI.
Go to the terminal and press `Ctrl+C`.
RAM note: run the UI only when you need to look at runs.
Do not leave it running all day on 8 GB RAM.

### Step 4: Prove reproducibility

Run the tracking script a second time:

```bash
PYTHONPATH=src python exercises/day12_track_training.py
```

The run IDs are new. The metrics must be identical.
Same data, same code, same seed, same versions → same metrics.
That is reproducibility, proven with your own runs.

### Step 5: Write your notes

Create `project/notes/day12.md`.
Answer in short sentences:

1. What four things control your training result?
2. Why pin versions with `==`?
3. What is the difference between a parameter and a metric?
4. What is an artifact? Give your example from today.
5. Why do you stop the MLflow UI when you finish?

## 4. Check yourself

The tracking script prints run IDs (different every time) and these metric lines.
The metric lines must match exactly, in both runs of Step 4:

```text
logistic-regression validation accuracy: 0.793
logistic-regression validation precision: 0.664
logistic-regression validation recall: 0.348
logistic-regression validation f1: 0.457
logistic-regression validation roc_auc: 0.773
random-forest validation accuracy: 0.766
random-forest validation precision: 0.553
random-forest validation recall: 0.332
random-forest validation f1: 0.415
random-forest validation roc_auc: 0.734
```

In the UI, the `churn` experiment contains your runs.
Each run shows parameters, metrics, and the `day12_metrics.txt` artifact.
Note: the week check script cannot see inside MLflow.
For today, your own eyes in the UI are the check.
Keep the run IDs in your notes. You need the idea of run IDs on Day 13.

## 5. Hint

<details>
<summary>Hint for track_run (open only if you are stuck)</summary>

The inside of the `with` block has this shape:

```python
with mlflow.start_run(run_name=model_type):
    mlflow.log_param("model_type", model_type)
    mlflow.log_param("random_state", RANDOM_STATE)
    mlflow.log_param("train_rows", train_rows)
    for name, value in metrics.items():
        mlflow.log_metric(f"validation_{name}", value)
    report = Path("day12_metrics.txt")
    report.write_text(
        "\n".join(f"{name}: {value:.3f}" for name, value in metrics.items())
    )
    mlflow.log_artifact(str(report))
    print(model_type, "run ID:", mlflow.active_run().info.run_id)
```

If `import mlflow` fails, the install did not work.
Run the install command from section 1 again and read its output.

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 12).

## 6. Say it simply

"Reproducibility means the same data, code, seed, and pinned library versions give the same result, and I track every training run in MLflow with its parameters, metrics, and artifacts so I can compare and repeat runs."

## Done when

- [ ] MLflow is installed from `requirements-tracking.txt`.
- [ ] `requirements.txt` pins your real numpy, pandas, scikit-learn, and pytest versions.
- [ ] `exercises/day12_track_training.py` creates two runs in the `churn` experiment.
- [ ] Both runs show parameters, validation metrics, and the artifact in the UI.
- [ ] A second run of the script gives identical metrics.
- [ ] You stopped the MLflow UI with `Ctrl+C`.
- [ ] `notes/day12.md` answers the five questions.
