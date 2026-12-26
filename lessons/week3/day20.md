# Day 20 — Observability: Logs, Metrics, Health Checks

**Time:** ~6 hours · **You need:** Day 15 (API), Day 18 (model version), Day 19 (batch). DevOps monitoring experience helps; every word is still defined.

## 1. The idea

Your API runs. Users get predictions.
Then one day predictions look wrong.
Or the API becomes slow.
How do you know? How do you find the cause?
That is observability.

New words first.

- **Observability**: the ability to understand what a system is doing from the outside, using the signals it emits. Signals are logs, metrics, and health checks.
- **Log**: a written record of an event, with a time. Example: "prediction made, probability 0.81, took 12 ms".
- **Structured log**: a log line written as JSON, with named fields. Machines can search and count fields. Free-text logs are hard to search. Structured logs are easy.
- **Metric**: a number measured over time. Examples: requests per minute, error rate, average latency.
- **Error rate**: failed requests divided by total requests. Example: 2 errors in 100 requests = 2%.
- **Health check**: an endpoint that answers "are you alive and ready?" Your `/health` from Day 15 is a health check.
- **Dashboard**: one screen with the important metrics as graphs and numbers. You look at it to see if the system is healthy.
- **Alert**: an automatic message when a metric crosses a limit. Example: "error rate above 5% for 10 minutes".

DevOps analogy: you know this from servers. CPU, memory, error logs, uptime checks.
ML adds two new questions:
Which model version made this prediction?
Are the predictions themselves changing over time?
The second question is drift. You study drift in Week 4.
Today you build the signals that make drift visible later.

What to log for each prediction:

- Event name: `prediction`.
- Model version: which model answered.
- Probability: what the model said.
- Latency in milliseconds: how long it took.
- Status: `ok` or `error`.

What to never log:

- Customer names, emails, phone numbers.
- `customer_id` or any ID that identifies a person.
- Raw input values tied to a person.

Why? Logs are copied, stored, and read by many people.
Sensitive data in logs is a privacy and security problem.
Log the behavior of the system, not the identity of the customer.
If you need to trace one request, use a random request ID that means nothing outside the system.

RAM note: logging is light. No Colima needed today.
Run the API locally only, and stop it when done.

## 2. Worked example

This tiny example makes one structured log line. It has no API.
Your exercise later will add real logging to your churn API.

```python
import json

log = {
    "event": "prediction",
    "model_version": "3",
    "probability": 0.81,
    "latency_ms": 12.4,
    "status": "ok",
}
print(json.dumps(log, sort_keys=True))
```

Line by line:

- `log` is a dictionary with named fields.
- `json.dumps(...)` turns the dictionary into JSON text.
- `sort_keys=True` sorts field names alphabetically. Same order every time. Easy to read, easy to search.

Exact output:

```text
{"event": "prediction", "latency_ms": 12.4, "model_version": "3", "probability": 0.81, "status": "ok"}
```

One line. One event. Every field has a name.
A tool can now answer questions like:
"How many predictions did model version 3 make?"
"How many had status error?"
"What was the average latency?"
With free text, those questions are painful. With structured logs, they are easy.

Notice what is not in the log: no customer ID, no name, no raw inputs.
Only system behavior. That is the rule from Section 1, applied.

## 3. Your turn

Work inside `project/` for all steps.
Run each step. Check the output. Then go to the next step.

### Step 1 — Add a logger to api.py (~45 minutes)

Open `src/churn_platform/api.py`.
Add these imports at the top, with the existing imports:

```python
import json
import logging
import time
```

Below the imports, before the `Customer` class, add:

```python
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("churn_api")
```

New words:

- **logging**: Python's built-in library for writing logs. Use it instead of `print` in services. It has levels like `INFO` (normal events) and `ERROR` (problems).
- `format="%(message)s"` means: print only the message, nothing extra. Your message will be JSON. Clean JSON lines are easy for tools to read.
- `logger` is the object you write logs with: `logger.info(...)`, `logger.error(...)`.

### Step 2 — Log every prediction (~60 minutes)

Change your `/predict` function to measure time and log one JSON line:

```python
@app.post("/predict")
def predict(customer: Customer):
    start = time.perf_counter()
    row = pd.DataFrame([customer.model_dump()])
    probability = float(model.predict_proba(row)[0, 1])
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    logger.info(
        json.dumps(
            {
                "event": "prediction",
                "model_version": MODEL_VERSION,
                "probability": round(probability, 4),
                "latency_ms": latency_ms,
                "status": "ok",
            },
            sort_keys=True,
        )
    )
    return {
        "churn_probability": round(probability, 4),
        "churn_prediction": int(probability >= THRESHOLD),
        "model_version": MODEL_VERSION,
    }
```

Line by line, the new parts:

- `start = time.perf_counter()` records the current time with high precision. `perf_counter` is Python's stopwatch.
- `latency_ms = round((time.perf_counter() - start) * 1000, 2)` computes elapsed seconds, converts to milliseconds, rounds to 2 decimals.
- `logger.info(json.dumps({...}, sort_keys=True))` writes one structured log line. Same shape as the worked example.
- The response to the user is unchanged. Logging must never change the answer.

Check your log fields against the rule: event, model version, probability, latency, status.
No customer ID. No raw inputs. Good.

### Step 3 — Make /health tell the truth (~30 minutes)

A health check should fail if the model is not loaded.
Update `/health`:

```python
@app.get("/health")
def health():
    return {
        "status": "ok" if model is not None else "error",
        "model_version": MODEL_VERSION,
        "model_loaded": model is not None,
    }
```

In your code, the model loads at startup or the program crashes. So `model` is never `None` today.
Still, write the check this way. It documents what "healthy" means: process alive and model loaded.
In bigger systems, health checks also test database connections and similar dependencies.
A **dependency** is another system your service needs to work.

Also learn the difference:

- **Liveness**: "Is the process running?" If not, restart it.
- **Readiness**: "Can it take traffic now?" Model loaded means ready. If not ready, send traffic elsewhere, but do not restart yet.

Your `/health` today covers both, simply. Kubernetes in Week 4 separates them.

### Step 4 — Run and read your logs (~45 minutes)

Start the API locally, like Day 15:

```bash
PYTHONPATH=src uvicorn churn_platform.api:app --host 127.0.0.1 --port 8000
```

In a second terminal, send three prediction requests. Reuse the Day 15 `curl` command. Change one value each time, for example `tenure_months` 7, then 24, then 60.

Look at the server terminal. Expected output shape, one JSON line per request:

```text
{"event": "prediction", "latency_ms": 8.31, "model_version": "dev", "probability": 0.1234, "status": "ok"}
```

Your latency and probability values will differ. The shape must match: one JSON object per line, with the five fields.

Also test `/health` and confirm `model_loaded` is `true` in the JSON response.

Stop the server with `Ctrl+C`.

### Step 5 — Count things from logs (~45 minutes)

Metrics come from counting log events.
Save some log lines to a file and count them.
Start the server again, but save its output:

```bash
PYTHONPATH=src uvicorn churn_platform.api:app --host 127.0.0.1 --port 8000 > notes/api.log 2>&1
```

Send a few requests from the second terminal. Then stop the server with `Ctrl+C`.

Now count predictions in the log file:

```bash
grep -c '"event": "prediction"' notes/api.log
```

`grep -c` counts lines that match the text.
Expected: the number of prediction requests you sent.

This is the seed of metrics: count events, divide errors by total for error rate, average the `latency_ms` values.
Real systems use tools like Prometheus and Grafana for this.
You do not install them today. They are heavy for 8GB RAM, and the idea matters more than the tool this week.
Know the names: **Prometheus** collects metrics. **Grafana** draws dashboards.

### Step 6 — Sketch your dashboard on paper (~45 minutes)

Write `notes/observability.md`. Design a simple dashboard with four panels.
For each panel write: metric, why it matters, alert limit.

Example shape (write your own limits and reasons):

| Panel | Metric | Why | Alert if |
|---|---|---|---|
| Traffic | Requests per minute | Sudden drop or spike means a problem | 0 requests for 30 min in work hours |
| Errors | Error rate | Users are failing | Above 5% for 10 min |
| Latency | p95 latency | Slow answers hurt users | Above 500 ms |
| Predictions | Mean probability per hour | Sudden change can mean bad data or drift | Change of more than 0.1 from yesterday |

New word: **p95 latency** means 95% of requests were faster than this value.
Averages hide slow requests. p95 shows them. Day 21 measures it for real.

Also write in the same file:

- The five fields you log per prediction, and why each is there.
- The data you refuse to log, and why.
- One sentence: what would you check first if mean probability suddenly doubled?

## 4. Check yourself

- Each `/predict` request writes exactly one JSON log line with `event`, `model_version`, `probability`, `latency_ms`, `status`.
- No log line contains `customer_id`, names, or raw inputs.
- `/health` returns `status`, `model_version`, and `model_loaded: true`.
- `grep -c` on the log file counts your prediction requests correctly.
- `notes/observability.md` has a four-panel dashboard sketch with alert limits.
- Server is stopped.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

The Day 15–20 checks should pass.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If you do not see your JSON log lines, check the logging setup. `logging.basicConfig(level=logging.INFO, ...)` must run before the first `logger.info` call. Also check you saved `api.py` and restarted the server. Old code keeps running until restart.

If log lines have extra text before the JSON, your `format` is not `"%(message)s"`. Uvicorn also writes its own lines; those are normal. Your lines are the ones that start with `{"event":`.

If `latency_ms` is always near 0, you probably placed `start` after the prediction. `start` must be the first line in the function.

If `grep -c` prints 0, check the exact text in the log file with `grep prediction notes/api.log`. Spacing in JSON matters for grep. Match what is really there.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"I log one structured JSON line per prediction with model version, probability, and latency — never customer identity — and watch traffic, error rate, p95 latency, and mean probability on a dashboard."

## Done when

- [ ] `api.py` logs one structured JSON line per prediction
- [ ] Log fields contain no sensitive data
- [ ] `/health` reports `model_loaded`
- [ ] You counted predictions from a log file with `grep -c`
- [ ] `notes/observability.md` sketches four dashboard panels with alerts
- [ ] Server is stopped
