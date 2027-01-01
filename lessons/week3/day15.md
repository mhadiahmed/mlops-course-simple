# Day 15 — Serve the Model with FastAPI

**Time:** ~6 hours · **You need:** Days 1–14 (trained churn model, MLflow basics, pytest basics). Your model: accuracy 79.3%, ROC-AUC 0.773.

## 1. The idea

Until now, your model lives in your training code.
Only you can use it.
Today you put the model behind a small web service.
Then other programs can ask it for predictions.

New words first. Read them slowly.

- **API**: a set of rules for how one program asks another program for something. Think of a waiter in a restaurant. You do not enter the kitchen. You ask the waiter. The waiter brings the answer.
- **Endpoint**: one address inside an API. Example: `/predict`. Each endpoint does one job.
- **Request**: the message a program sends to an endpoint. It can carry data.
- **Response**: the message the endpoint sends back.
- **JSON**: a text format for data. It looks like a Python dictionary. Example: `{"tenure_months": 7}`.
- **Server**: a program that waits for requests and sends responses.
- **FastAPI**: a Python library for building APIs. It is small and fast.
- **Uvicorn**: the server program that runs your FastAPI code.
- **Pydantic**: a library that checks incoming data. It checks types. Example: `tenure_months` must be a number, not text.
- **Validation**: checking that input data is correct before you use it.

DevOps analogy: you already know health checks and HTTP services from DevOps work.
This is the same idea.
The only new part is this: one endpoint runs your model.

Your API will have two endpoints:

1. `GET /health` — "Is the service alive?" It returns a small JSON message.
2. `POST /predict` — "Will this customer churn?" You send customer data. It returns a probability.

`GET` means "give me information".
`POST` means "here is data, please process it".

One important rule: **load the model one time, at startup**.
Do not load the model for every request.
Loading a model from disk is slow.
Load it once. Keep it in memory. Use it for all requests.

Second rule: **validate every input**.
Bad input must get a clear error.
Bad input must never reach the model.
Pydantic does this check for you.

RAM warning for your MacBook Air M1 with 8GB RAM:
run one heavy thing at a time.
Today that means: the API server only.
Close other heavy programs before you start.

## 2. Worked example

This example is tiny. It has no model.
It shows the shape of a FastAPI app.
Your exercise later will be different: it will use the real churn model.

```python
# hello_api.py
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class AddRequest(BaseModel):
    a: float
    b: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/add")
def add(request: AddRequest):
    return {"result": request.a + request.b}
```

Line by line:

- `app = FastAPI()` creates the API object.
- `class AddRequest(BaseModel)` defines the shape of the input.
- `a: float` means: the field `a` must be a number.
- `@app.get("/health")` connects the function below it to `GET /health`.
- `@app.post("/add")` connects the function below it to `POST /add`.
- `request: AddRequest` tells FastAPI: check the input with Pydantic first.
- `return {"result": ...}` sends JSON back. FastAPI converts the dictionary to JSON for you.

You run it with Uvicorn:

```bash
uvicorn hello_api:app --host 127.0.0.1 --port 8000
```

- `hello_api` is the file name, without `.py`.
- `app` is the variable name inside the file.
- `127.0.0.1` means: only your own computer can connect.
- `8000` is the port. A port is like a door number on your computer.

Then, in a second terminal, you send a request with `curl`.
`curl` is a command-line tool that sends HTTP requests.

```bash
curl http://127.0.0.1:8000/health
```

Expected output shape:

```json
{"status":"ok"}
```

```bash
curl -X POST http://127.0.0.1:8000/add \
  -H "Content-Type: application/json" \
  -d '{"a": 2, "b": 3}'
```

Expected output shape:

```json
{"result":5.0}
```

Now send bad input. Send text where a number must be:

```bash
curl -X POST http://127.0.0.1:8000/add \
  -H "Content-Type: application/json" \
  -d '{"a": "hello", "b": 3}'
```

Expected output shape: an error message with status code `422`.
Status code 422 means: "your input is not valid".
Pydantic found the problem. Your function never ran.
This is validation. It protects your code.

Press `Ctrl+C` in the server terminal to stop the server.
Always stop the server when you finish. It uses RAM.

## 3. Your turn

Work inside the `project/` folder for all steps.
Run each step. Check the output. Then go to the next step.

### Step 1 — Install the serving libraries (~30 minutes)

Create a file `requirements-serving.txt` in `project/`:

```text
fastapi
uvicorn
pydantic
pandas
scikit-learn
joblib
httpx
```

This file lists only the libraries the API needs.
It does not list training-only or notebook libraries.
A small list means a smaller, faster service later.

Install it into your virtual environment:

```bash
python -m pip install -r requirements-serving.txt
```

Run after this step: `pip list` and check that `fastapi` and `uvicorn` are in the list.

### Step 2 — Find your model file (~15 minutes)

The API needs your trained pipeline saved to a file:
`models/model.joblib`, inside `project/`.
Training alone does not save it, so save it now:

```bash
mkdir -p models
PYTHONPATH=src python -c "import joblib; from churn_platform.data import load_data, split_data; from churn_platform.train import train_model; X_train, _, _, y_train, _, _ = split_data(load_data()); joblib.dump(train_model(X_train, y_train), 'models/model.joblib')"
ls models/
```

You should see `model.joblib` in the list.

If your model file has a different path, do not move it.
You will set the path with an environment variable in Step 4.
An **environment variable** is a setting you give to a program from outside the code.
Example: `MODEL_PATH=models/my_model.joblib`.
This is a DevOps habit you already know: config outside code.

### Step 3 — Write the input shape (~45 minutes)

Open `src/churn_platform/api.py`. It is a stub from Week 1.
A **stub** is an empty starting file with TODO comments.

First, write only the imports and the input class.
The input fields are the six feature columns from `data/churn.csv`.
Do not include `customer_id`. It is an ID, not a feature.
Do not include `churned`. It is the answer. The model must never see it. That would be leakage, from Week 2.

```python
import os

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field


class Customer(BaseModel):
    tenure_months: int = Field(ge=0)
    monthly_charges: float = Field(ge=0)
    support_tickets: int = Field(ge=0)
    late_payments: int = Field(ge=0)
    usage_hours: float = Field(ge=0)
    contract_type: str
```

`Field(ge=0)` means: the value must be greater than or equal to 0.
Negative tenure is impossible. Pydantic will reject it with status 422.

Run after this step: check the file has no syntax errors.

```bash
python -m py_compile src/churn_platform/api.py
```

No output means no syntax error.

### Step 4 — Load the model once, add /health (~45 minutes)

Add this below the `Customer` class:

```python
MODEL_PATH = os.getenv("MODEL_PATH", "models/model.joblib")
MODEL_VERSION = os.getenv("MODEL_VERSION", "dev")
THRESHOLD = 0.5

app = FastAPI(title="Churn API")
model = joblib.load(MODEL_PATH)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}
```

Read it carefully:

- `os.getenv("MODEL_PATH", "models/model.joblib")` reads the environment variable. If it is not set, it uses the default path.
- `MODEL_VERSION` names which model version is running. You will use it again on Day 18 and Day 20.
- `THRESHOLD = 0.5` is the decision threshold from Week 2. If you chose a different threshold in Week 2, use your value.
- `model = joblib.load(MODEL_PATH)` runs one time, when the file is first loaded. This is "load once at startup".


### Step 4b — Load the champion from the MLflow registry (~60 minutes)

Until now the API loads a joblib file. That works, but it wastes Days 12–13:
you registered model versions, wrote promotion criteria, promoted one version
to the `champion` alias, and drilled rollback. If serving reads a loose file,
none of that controls what actually runs in production. Anyone can overwrite
the file and nobody knows which version is live.

The production rule is: **the registry is the source of truth, the file is
only a fallback.**

New words:

- **Model URI**: an address MLflow understands, like a URL for a model.
  `models:/churn-model@champion` means: in the registry, the model named
  `churn-model`, at the version the `champion` alias points to.
- **Alias**: a named pointer to one version (Day 13). Promotion and rollback
  only move this pointer. Serving code never changes.
- **Fallback**: a second choice used only when the first choice fails. Here:
  if the registry cannot be reached, load `models/model.joblib` so the API
  still starts, and say so honestly in `/health`.

Worked example first, in a tiny script. This is the whole idea in 6 lines:

```python
# exercises/day15_load_champion.py
import os

os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE", "true")

import mlflow.sklearn

model = mlflow.sklearn.load_model("models:/churn-model@champion")
print(type(model).__name__)
```

Line by line:

- `os.environ.setdefault(...)` sets the same variable you exported by hand on
  Days 12–13, so the local file store is allowed. `setdefault` means: set it
  only if it is not already set.
- `import mlflow.sklearn` loads the sklearn flavor of MLflow, the part that
  knows how to load sklearn pipelines. (This is also the import that silences
  the Pyright warning you saw on Day 13.)
- `mlflow.sklearn.load_model("models:/churn-model@champion")` asks the
  registry: give me the version `champion` points to. It returns the same
  Pipeline object joblib would return.
- Run it from `project/`, because the local registry lives in `./mlruns`
  there: `PYTHONPATH=src python exercises/day15_load_champion.py`
- Expected output: `Pipeline`

If it fails with "model not found", your registry is empty in this folder:
rerun the Day 13 register script from `project/` first, then try again.

Now wire it into the API. Replace the single `model = joblib.load(...)` line
from Step 4 with a small loader function. Write it yourself from this shape:

1. Read `MODEL_URI` from the environment, default
   `models:/churn-model@champion`. Read `MODEL_PATH` as before.
2. Try to load from the registry with `mlflow.sklearn.load_model(MODEL_URI)`.
   Remember the file-store variable must be set before MLflow loads.
3. If that raises an exception, print a clear warning, then load the joblib
   file instead. Never fail silently: a fallback you cannot see is a lie
   about which model is serving.
4. Record where the model came from in a variable, for example
   `MODEL_SOURCE = "registry"` or `"file-fallback"`, and return it from
   `/health` next to `model_version`.
5. For `model_version`, ask the registry which version `champion` points to
   with `MlflowClient().get_model_version_by_alias("churn-model", "champion")`
   and use its `.version`. On fallback, report `"file"`.

Expected `/health` output shape now:

```json
{"status":"ok","model_version":"1","model_source":"registry"}
```

Your version number will be your champion's version.

Then prove promotion and rollback are real, end to end:

1. Start the API. Check `/health`: note the version.
2. Stop the API. Run your Day 13 rollback drill script so `champion` moves
   to the other version and back, or move the alias by hand in a small script.
3. Start the API again. `/health` must show the version the alias points to
   now, with no code change and no file change.

That restart check is the whole point: **changing what serves is now a
registry operation, not a code or file operation.**

Add `mlflow==3.19.0` to `requirements-serving.txt`, because the API now
needs MLflow at startup. Pin it, same as Day 12: an unpinned MLflow already
broke your file store once.

Interview sentence: "Serving loads the champion alias from the MLflow
registry at startup, reports the exact version in `/health`, and falls back
to a packaged joblib artifact only if the registry is unreachable — so
promotion and rollback are registry operations, not redeploys."

### Step 5 — Add /predict (~60 minutes)

Add this below `/health`:

```python
@app.post("/predict")
def predict(customer: Customer):
    row = pd.DataFrame([customer.model_dump()])
    probability = float(model.predict_proba(row)[0, 1])
    return {
        "churn_probability": round(probability, 4),
        "churn_prediction": int(probability >= THRESHOLD),
        "model_version": MODEL_VERSION,
    }
```

Line by line:

- `customer.model_dump()` turns the Pydantic object into a dictionary.
- `pd.DataFrame([ ... ])` makes a table with one row. Your pipeline was trained on a DataFrame, so it expects a DataFrame. Column names must match training.
- `model.predict_proba(row)` returns probabilities for class 0 and class 1.
- `[0, 1]` means: first row, second column. That is the probability of churn (class 1).
- `churn_prediction` is 1 if the probability is at or above the threshold. Else it is 0.

### Step 6 — Run the server and test with curl (~60 minutes)

Start the server from `project/`:

```bash
PYTHONPATH=src uvicorn churn_platform.api:app --host 127.0.0.1 --port 8000
```

`PYTHONPATH=src` tells Python where to find the `churn_platform` package.
Leave this terminal open. The server is running.

Open a second terminal. Test `/health`:

```bash
curl http://127.0.0.1:8000/health
```

Expected output shape:

```json
{"status":"ok","model_version":"dev"}
```

Test `/predict` with one customer:

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "tenure_months": 7,
    "monthly_charges": 60.6,
    "support_tickets": 2,
    "late_payments": 1,
    "usage_hours": 49.8,
    "contract_type": "two_year"
  }'
```

Expected output shape (your probability value will be your model's value):

```json
{"churn_probability":0.1234,"churn_prediction":0,"model_version":"dev"}
```

The probability is a number between 0 and 1.
`churn_prediction` is 0 or 1.

Now test validation. Send a negative tenure:

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"tenure_months": -5, "monthly_charges": 60.6, "support_tickets": 2, "late_payments": 1, "usage_hours": 49.8, "contract_type": "two_year"}'
```

Expected: status 422 and an error message about `tenure_months`.
The model did not run. Validation stopped the bad input.

Try one more: remove `contract_type` from the JSON.
Expected: status 422 again. A required field is missing.

### Step 7 — Stop and write notes (~30 minutes)

Stop the server with `Ctrl+C`.
Write 5 lines in `notes/day15.md`:

- What does `/health` return?
- What does `/predict` need, and what does it return?
- Why do we load the model one time?
- What happens with bad input?

## 4. Check yourself

- `GET /health` returns JSON with `"status": "ok"`.
- `POST /predict` with valid data returns `churn_probability` (0 to 1), `churn_prediction` (0 or 1), and `model_version`.
- `POST /predict` with negative `tenure_months` returns status 422.
- `POST /predict` with a missing field returns status 422.
- The server starts with one command and stops with `Ctrl+C`.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

Some checks are for later days this week. That is normal today.
The Day 15 checks should pass.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If Uvicorn says `ModuleNotFoundError: No module named 'churn_platform'`, you forgot `PYTHONPATH=src`, or you are not inside `project/`.

If the model file is not found, check the path with `ls models/`. Then start the server with your real path, for example: `MODEL_PATH=models/my_model.joblib PYTHONPATH=src uvicorn churn_platform.api:app --host 127.0.0.1 --port 8000`.

If `/predict` returns status 500, read the server terminal. The error is printed there. A common cause: a column name in `Customer` does not match the training column name.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"I serve the model with FastAPI, load it once at startup, validate every request with Pydantic, and expose `/health` and `/predict` endpoints."

## Done when

- [ ] `requirements-serving.txt` exists and is installed
- [ ] `src/churn_platform/api.py` has `Customer`, `/health`, and `/predict`
- [ ] The model loads one time at startup, from the MLflow registry `champion` alias, with joblib file fallback
- [ ] `/health` reports the real champion version and model source
- [ ] Moving the alias and restarting changes the served version with no code change
- [ ] `curl` to `/health` returns `"status": "ok"`
- [ ] `curl` to `/predict` returns a probability and a prediction
- [ ] Bad input returns status 422
- [ ] Server is stopped and `notes/day15.md` is written
