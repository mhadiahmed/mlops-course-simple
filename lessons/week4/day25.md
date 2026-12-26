# Day 25 — Orchestration: Run the Training Pipeline as Tasks

**Time:** ~6 hours · **You need:** Week 2 (training + MLflow registry), Week 3 (GitHub Actions). Your `src/churn_platform/pipeline.py` has TODO stubs.

## 1. The idea

Until now, you ran training by hand. You typed a command. You watched it. You decided what to do next.

In a real job, training must run on a schedule, for example every Monday at 02:00. Nobody watches it at 02:00. The system must run the steps in order, stop when a step fails, retry when a retry makes sense, and tell a human when something is wrong.

**Orchestration** means: a tool runs a set of steps in the right order, on a schedule, and handles failures. The tool that does this is an **orchestrator**.

New words, defined simply:

- **Task:** one step with one job. "Load data" is a task. "Train model" is a task.
- **Pipeline:** tasks connected in order. The output of one task is the input of the next.
- **Flow:** Prefect's word for a pipeline. A flow is a Python function that calls tasks.
- **Prefect:** a Python orchestration tool. You mark functions as tasks and flows with decorators. A **decorator** is the `@name` line above a function. You saw decorators in FastAPI (`@app.get(...)`).
- **Cron:** the old, simple scheduler built into Linux and macOS. Cron runs a command at set times. It does not know about tasks. It only starts one command.
- **Schedule:** the rule for when a pipeline runs. "Every Monday 02:00" is a schedule.
- **Retry:** run a failed task again. Retries help with temporary problems, like a short network failure.
- **Idempotent:** a task is idempotent if running it twice gives the same result as running it once. Example: "write model version 5" is safe to repeat. "Add 1 to the version counter" is not, because two runs add 2. Idempotent tasks make retries safe.

DevOps analogy: GitHub Actions is orchestration for code changes — steps in order, stop on failure. A training pipeline is the same idea, but the trigger is a clock or new data, not a git push.

**Tool choice for your laptop:** do **not** install Apache Airflow locally. Airflow is a popular orchestrator, but it is heavy: it needs a database, a scheduler, and a web server. On 8 GB of RAM it will make your laptop slow. Today you learn the concepts with plain Python functions and a cron line. Prefect concepts are explained because Prefect is lighter and Python-first, but installing it is optional. In interviews, explain the concepts and say which tool you would pick and why.

## 2. Worked example

This tiny example checks a data file. It is not your churn pipeline. It shows the task/flow shape with plain Python — no new library needed.

```python
def load_rows():
    print("task: load_rows")
    return [10, 20, 30]

def check_rows(rows):
    print("task: check_rows")
    if len(rows) == 0:
        raise ValueError("no rows")
    return len(rows)

def report(count):
    print(f"task: report -> {count} rows OK")

def main_flow():
    rows = load_rows()
    count = check_rows(rows)
    report(count)

if __name__ == "__main__":
    main_flow()
```

Line by line:

- Each small function is one task. It does one job.
- `check_rows` raises an error if the data is empty. **Raise** means: stop and signal failure. The flow stops. `report` never runs. This is correct behavior: bad data must stop the pipeline.
- `main_flow` calls the tasks in order and passes outputs to the next task.
- The `if __name__ == "__main__":` block runs the flow when you run the file directly.

Expected output:

```text
task: load_rows
task: check_rows
task: report -> 3 rows OK
```

With Prefect, the same code gets two decorators and gains retries and a schedule UI:

```python
from prefect import flow, task

@task(retries=2, retry_delay_seconds=30)
def load_rows():
    ...

@flow
def main_flow():
    ...
```

`retries=2` means: if the task fails, try again up to 2 more times, waiting 30 seconds between tries. Only retry tasks that are idempotent or fail for temporary reasons. Never retry a task that failed because the data is wrong — the data will still be wrong.

A cron schedule for the plain Python version looks like this:

```text
0 2 * * 1  cd /path/to/project && PYTHONPATH=src python -m churn_platform.pipeline >> logs/pipeline.log 2>&1
```

Read it left to right: minute 0, hour 2, any day of month, any month, day of week 1 (Monday). Then the command. `>> logs/pipeline.log 2>&1` saves all output to a log file, so you can read what happened at 02:00.

## 3. Your turn

Work in `project/src/churn_platform/pipeline.py`. It has TODO stubs. Replace them with real tasks. Use your existing training and MLflow code from Week 2 — import it, do not copy it.

**Step 1.** Write these task functions, each printing its name when it starts:

1. `load_data()` — loads the churn data, returns it.
2. `validate_data(df)` — checks the data: not empty, expected columns present, no missing values in key columns. Raise `ValueError` with a clear message if a check fails.
3. `train_model(df)` — trains the model, returns the model and its metrics. A **metric** is a number that measures quality, like accuracy from Week 1.
4. `evaluate_model(metrics)` — compares the new metrics with the current production model in the MLflow registry. Returns `True` only if the new model is better. (Day 27 explains this guardrail in depth.)
5. `register_model(model, metrics)` — registers the model in MLflow. Only called when evaluation passes.

Run after this step: `python -c "import src.pipeline"` from `project/` — it must import with no error. If your project layout differs, adjust the import to match your Week 2 structure.

**Step 2.** Write `main_flow()` that calls the tasks in order. If `evaluate_model` returns `False`, print a clear message like `"new model is not better; keeping current production model"` and stop without registering. Wrap the flow in a try/except that prints the error and re-raises it, so cron or CI sees a failure exit code. An **exit code** is the number a program returns when it ends: 0 means success, anything else means failure.

Run after this step: `PYTHONPATH=src python -m churn_platform.pipeline`. Watch the task names print in order.

**Step 3.** Test the failure path. Temporarily break one validation check (for example, require a column that does not exist). Run the pipeline. It must stop at `validate_data`, print a clear error, and not train. Then remove the break and run again to confirm success.

**Step 4.** Add a retry only where it makes sense. Write a small helper `run_with_retries(fn, retries=2)` that calls a function, and on failure waits and tries again. Use it for `load_data` only. Add a comment explaining why training and validation do not get retries. (Hint: wrong data does not fix itself.)

**Step 5.** In `project/notes/day25.md`, write: your pipeline tasks in order, the cron line for "every Monday 02:00" with your real project path, which tasks are idempotent and why, and one sentence on when you would choose Airflow, Prefect, or plain cron. Do not install Airflow. Do not add the cron job to your laptop unless you want it — writing the line in notes is enough.

## 4. Check yourself

- `PYTHONPATH=src python -m churn_platform.pipeline` prints task names in order and finishes with exit code 0. Check with `echo $?` right after the run.
- With broken validation, the pipeline stops early, prints a clear error, and the exit code is not 0.
- A worse model is not registered. The message says the current model stays.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: the pipeline registers a model even when evaluation fails</summary>

Check the order in `main_flow`. `register_model` must be inside the `if` block that checks the evaluation result, not after it. Also check that `evaluate_model` compares against the production model, not against zero.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"Orchestration runs my training steps as tasks in order, on a schedule, stops on failure, retries only safe steps, and never registers a worse model."

## Done when

- [ ] `src/churn_platform/pipeline.py` has 5 tasks and a `main_flow` that calls them in order.
- [ ] Bad data stops the pipeline before training, with a clear error.
- [ ] Only `load_data` has retries, with a comment explaining why.
- [ ] `notes/day25.md` has the cron line and the Airflow/Prefect/cron choice.
- [ ] I did not install Airflow.
