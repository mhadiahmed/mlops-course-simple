# Day 13: Model Registry — Versions, Promotion, and Rollback

**Time:** ~6 hours · **You need:** Day 12 (MLflow tracking), Day 9 (model comparison)

## 1. The idea

On Day 12 you saved runs.
A run is history: "this training happened, with these settings and metrics".
Today you answer a different question:
**Which model is the chosen model right now?**
The answer lives in the **model registry**.

### New words

- A **model registry** is a catalog of trained models.
  **Catalog** means an organized list.
  Each model in the catalog has a name and versions.
  Your model name is `churn-model`.
- A **model version** is one saved copy of the model.
  First registration: version 1. Second: version 2. And so on.
  Versions never change after registration.
  A new training makes a new version, not an edit.
- To **register** a model means to add it to the registry as a new version.
- A **candidate** is a new version that wants to become the chosen model.
  It must prove it is good enough first.
- The **champion** is the currently chosen version.
  Other code loads the champion, not a version number.
- An **alias** is a name that points to one version.
  `champion` is an alias.
  Today it points to version 1.
  Tomorrow it can point to version 3.
  Code that loads `churn-model@champion` does not change.
  Only the pointer moves.
- **Promotion** means moving the `champion` alias to a new version.
  **Promote** is the verb.
- **Rollback** means moving the alias back to the previous version.
  You roll back when the new version has a problem.
  Rollback is fast because old versions still exist.

DevOps analogy: this is exactly a software release.
Model versions are like container image tags: `churn-model:1`, `churn-model:2`.
The `champion` alias is like the `stable` tag, or the production deployment pointer.
Promotion is a deployment.
Rollback is redeploying the previous image.
You never edit a released image. You release a new one.
Same rule for models: never edit a version. Register a new one.

### Promotion criteria

**Criteria** means rules for a decision.
One rule is a **criterion**. Criteria is the plural form.
Promotion must follow criteria, not feelings.
Write the criteria before you see the candidate's scores.
Then the decision is mechanical and honest.

Your criteria for the churn model:

1. Validation ROC-AUC is at least 0.77.
2. Validation recall is at least 0.30.
3. Validation ROC-AUC is better than the current champion.

Why these numbers?
Logistic regression has ROC-AUC 0.773 and recall 0.348.
The minimums are a little below the champion.
A candidate must clear the minimums and beat the champion.
A candidate that is only "almost as good" does not get promoted.
Changing production has risk. The gain must be real.

Why validation metrics, not test metrics?
Validation is for choosing. Test is for one final check.
If you choose with the test set, the test set becomes validation.
Then you have no honest final check left.

Today's plan:

- Register logistic regression. It becomes a version.
  It passes the minimums. Promote it to `champion`.
- Register the random forest. It becomes the next version.
  Its ROC-AUC is 0.734. It fails criterion 1 and criterion 3.
  Do not promote it. It stays a candidate in the registry.
- Practice rollback: move `champion` to the candidate, then move it back.
  This is a drill. **Drill** means practice for a real emergency.
  At the end, `champion` points to logistic regression again.

The registry lives in the same local file store as tracking: `mlruns/`.
No new install today. MLflow from Day 12 is enough.

## 2. Worked example

First, the promotion decision as plain code. No MLflow needed.
Save this as `project/exercises/day13_worked_example.py`.
Run it from the `project/` folder:

```bash
python exercises/day13_worked_example.py
```

```python
MIN_ROC_AUC = 0.77
MIN_RECALL = 0.30


def should_promote(metrics, champion_metrics):
    if metrics["roc_auc"] < MIN_ROC_AUC:
        return False
    if metrics["recall"] < MIN_RECALL:
        return False
    if champion_metrics is not None and metrics["roc_auc"] <= champion_metrics["roc_auc"]:
        return False
    return True


champion = {"roc_auc": 0.773, "recall": 0.348}
candidate = {"roc_auc": 0.734, "recall": 0.332}
print("Promote candidate:", should_promote(candidate, champion))

better = {"roc_auc": 0.790, "recall": 0.360}
print("Promote better model:", should_promote(better, champion))
```

Exact output:

```text
Promote candidate: False
Promote better model: True
```

Line by line:

- `MIN_ROC_AUC` and `MIN_RECALL` are the minimum criteria.
- `should_promote(metrics, champion_metrics)` takes two dictionaries.
  `metrics` is the candidate. `champion_metrics` is the current champion.
- First check: ROC-AUC below 0.77 → `False`. No promotion.
- Second check: recall below 0.30 → `False`.
- Third check: ROC-AUC not better than the champion → `False`.
  `champion_metrics is not None` means "a champion exists".
  For the first model ever, there is no champion, so this check is skipped.
  `None` means "nothing" or "no value".
- If all checks pass, return `True`.
- The candidate is the random forest: ROC-AUC 0.734.
  It fails the first check. Result: `False`.
- The better model has ROC-AUC 0.790 and recall 0.360.
  It passes all checks. Result: `True`.

Now the MLflow registry code you will use in the exercise.
Read it. Do not run it yet.
You run it inside your exercise script, after training:

```python
mlflow.sklearn.log_model(model, "model", registered_model_name="churn-model")
```

This saves the model as an artifact and registers it as a new version of `churn-model`.
`"model"` is the artifact name inside the run.

```python
from mlflow.tracking import MlflowClient

client = MlflowClient()
client.set_registered_model_alias("churn-model", "champion", version)
```

`MlflowClient` is the object for registry operations.
`set_registered_model_alias` moves the `champion` pointer to `version`.
Promotion and rollback are both this one call.
Only the version number changes.

```python
model = mlflow.sklearn.load_model("models:/churn-model@champion")
```

This loads the champion version, whichever version that is today.
Production code uses this address.
It never hard-codes a version number.

## 3. Your turn

Work from the `project/` folder.
MLflow must be installed (Day 12).
All MLflow commands today use the same local store: `file:./mlruns`.

### Step 1: Register and promote

Create `project/exercises/day13_register_model.py`.
Start from this skeleton.
You write the `TODO` parts.

```python
import mlflow
from mlflow.tracking import MlflowClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from churn_platform.config import RANDOM_STATE
from churn_platform.data import load_data, split_data
from churn_platform.evaluate import evaluate_model
from churn_platform.features import build_preprocessor
from churn_platform.train import train_model

MODEL_NAME = "churn-model"
MIN_ROC_AUC = 0.77
MIN_RECALL = 0.30


def should_promote(metrics, champion_metrics):
    # TODO 1: write the three criteria checks from the worked example.
    ...


def register(model, model_type, metrics):
    with mlflow.start_run(run_name=f"register-{model_type}"):
        mlflow.log_param("model_type", model_type)
        mlflow.log_param("random_state", RANDOM_STATE)
        for name, value in metrics.items():
            mlflow.log_metric(f"validation_{name}", value)
        # TODO 2: log and register the model with MODEL_NAME.
    client = MlflowClient()
    versions = client.search_model_versions(f"name = '{MODEL_NAME}'")
    return max(int(version.version) for version in versions)


def main():
    mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("churn")
    client = MlflowClient()

    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    logistic = train_model(X_train, y_train)
    logistic_metrics = evaluate_model(logistic, X_val, y_val)
    logistic_version = register(logistic, "logistic-regression", logistic_metrics)
    print(f"Logistic registered as version {logistic_version}")
    print(f"Logistic validation roc_auc: {logistic_metrics['roc_auc']:.3f}")
    print(f"Logistic validation recall: {logistic_metrics['recall']:.3f}")
    if should_promote(logistic_metrics, None):
        # TODO 3: set the champion alias to logistic_version.
        print(f"Promoted version {logistic_version} to champion")

    forest = Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    forest.fit(X_train, y_train)
    forest_metrics = evaluate_model(forest, X_val, y_val)
    forest_version = register(forest, "random-forest", forest_metrics)
    print(f"Random forest registered as version {forest_version}")
    print(f"Random forest validation roc_auc: {forest_metrics['roc_auc']:.3f}")
    print(f"Random forest validation recall: {forest_metrics['recall']:.3f}")
    if should_promote(forest_metrics, logistic_metrics):
        # TODO 4: set the champion alias to forest_version.
        print(f"Promoted version {forest_version} to champion")
    else:
        print(f"Version {forest_version} not promoted: criteria not met")

    champion = client.get_model_version_by_alias(MODEL_NAME, "champion")
    print(f"Champion is version {champion.version}")


if __name__ == "__main__":
    main()
```

Notes:

- `search_model_versions` lists all versions of the model.
  `max(...)` takes the largest version number: the one you just registered.
- `get_model_version_by_alias` asks: "which version is champion now?".
- TODO 2 is one line: `mlflow.sklearn.log_model(...)` from section 2.
- TODO 3 and TODO 4 are one line each:
  `client.set_registered_model_alias(MODEL_NAME, "champion", <version>)`.

Run it:

```bash
PYTHONPATH=src python exercises/day13_register_model.py
```

### Step 2: See it in the UI

Start the UI, look, then stop it with `Ctrl+C`:

```bash
mlflow ui --backend-store-uri file:./mlruns --port 5000
```

Open `http://127.0.0.1:5000`.
Find the Models page. Open `churn-model`.
You must see at least two versions.
The `champion` alias must point to the logistic regression version.
RAM note: stop the UI when you finish looking.

### Step 3: Rollback drill

Create `project/exercises/day13_rollback.py`.
This script moves `champion` to the newest version, then moves it back.
Write it from this specification:

1. Set the tracking URI to `file:./mlruns`. Make an `MlflowClient`.
2. Get the current champion version with `get_model_version_by_alias`.
3. List versions with `search_model_versions`.
   The candidate is the largest version number.
4. Print the champion version and the candidate version.
5. Set the `champion` alias to the candidate. Print a message.
6. Set the `champion` alias back to the old champion version. Print a message.
7. Load the model with `mlflow.sklearn.load_model("models:/churn-model@champion")`.
   Print the type name: `type(model).__name__`.

Run it:

```bash
python exercises/day13_rollback.py
```

This script needs no `PYTHONPATH`. It does not import your package.
It only talks to MLflow.
After the drill, `champion` points to logistic regression again.
Nothing is lost. Both versions still exist.
That is why rollback is safe.

### Step 4: Write your notes

Create `project/notes/day13.md`.
Answer in short sentences:

1. What is the difference between a run and a model version?
2. What does the `champion` alias do?
3. Why write promotion criteria before seeing candidate scores?
4. Why use validation metrics for promotion, not test metrics?
5. How is rollback like redeploying a previous container image?

## 4. Check yourself

First run of the register script, with a new registry, prints:

```text
Logistic registered as version 1
Logistic validation roc_auc: 0.773
Logistic validation recall: 0.348
Promoted version 1 to champion
Random forest registered as version 2
Random forest validation roc_auc: 0.734
Random forest validation recall: 0.332
Version 2 not promoted: criteria not met
Champion is version 1
```

Important: version numbers grow every time you register.
If you run the script again, you get versions 3 and 4, then 5 and 6.
The pattern stays the same:
logistic version is promoted, forest version is not,
and `Champion is version <logistic version>` at the end.
The metrics must match exactly every time. That is Day 12 reproducibility.

The rollback drill prints this pattern
(version numbers depend on how many times you registered):

```text
Champion before drill: version 1
Candidate version: 2
Champion during drill: version 2
Champion after rollback: version 1
Loaded model type: Pipeline
```

`Loaded model type: Pipeline` proves the champion loads correctly.
The loaded model is your full pipeline: preprocessing plus logistic regression.
Note: the week check script cannot see inside MLflow.
Your check today is the printed output plus the Models page in the UI.

## 5. Hint

<details>
<summary>Hint for the TODO parts (open only if you are stuck)</summary>

TODO 1 is the `should_promote` function from the worked example.
Copy its logic. Do not copy the print lines.
TODO 2:

```python
mlflow.sklearn.log_model(model, "model", registered_model_name=MODEL_NAME)
```

TODO 3:

```python
client.set_registered_model_alias(MODEL_NAME, "champion", logistic_version)
```

TODO 4 is the same line with `forest_version`.
For the rollback script, the alias calls are the same shape.
First call: candidate version. Second call: old champion version.

</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md) (Day 13).

## 6. Say it simply

"The model registry stores immutable model versions, promotion moves the champion alias to a version that passes written validation criteria, and rollback moves the alias back to the previous version, like redeploying a previous release."

## Done when

- [ ] `churn-model` exists in the registry with at least two versions.
- [ ] The `champion` alias points to the logistic regression version.
- [ ] The random forest version is registered but not promoted, with the criteria message printed.
- [ ] The rollback drill moves the alias and moves it back, and the champion loads as a `Pipeline`.
- [ ] You saw the versions on the Models page and stopped the UI.
- [ ] `notes/day13.md` answers the five questions.
