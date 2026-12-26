# Day 21 — Measure Latency and Resources on Your M1

**Time:** ~6 hours · **You need:** Days 15–20 (API, Docker, CI, gate, batch, observability). This is also Week 3 review and checkpoint day.

## 1. The idea

All week you built serving machinery.
Today you measure it.
Guessing is not engineering. Numbers are engineering.

New words first.

- **Latency**: time for one request, send to answer. You met this word on Day 19. Today you measure it properly.
- **Percentile**: a value that a percentage of requests beat. **p50** is the middle value: half of requests were faster. **p95** means 95% of requests were faster. Only the slowest 5% were slower.
- **Average (mean)**: sum of values divided by count. One very slow request can hide inside a good average. That is why engineers report p95, not only average.
- **Warm-up**: the first request is often slower. The model and libraries finish loading, caches fill. A **cache** is saved work reused later. So you send a few warm-up requests and do not count them.
- **Resource usage**: how much CPU and RAM a program uses while running.
- **Baseline**: a measured number you compare future numbers against. Today's numbers are your baseline.

DevOps analogy: this is load testing's small cousin.
Not a full load test with thousands of users.
Just honest measurement of your service on your hardware.
On an 8GB M1, honest measurement also protects you:
you learn what your machine can and cannot do.

RAM rules for today, strict:

- Measure the local API first. Stop it.
- Then measure the container. Stop it and stop Colima.
- Never run both at the same time. One heavy thing at a time.

Your numbers will be your numbers.
Another Mac gives different numbers. That is expected.
What matters: correct method, recorded results, sensible conclusions.

## 2. Worked example

This tiny example computes percentiles from a list of latencies.
It uses toy numbers. Your exercise later will measure real requests.

```python
import math

latencies_ms = [42, 10, 18, 12, 15, 11, 13, 14, 16, 20]
ordered = sorted(latencies_ms)


def percentile(values, p):
    ordered = sorted(values)
    index = math.ceil(p / 100 * len(ordered)) - 1
    return ordered[index]


print("sorted:", ordered)
print("p50:", percentile(latencies_ms, 50))
print("p95:", percentile(latencies_ms, 95))
print("max:", ordered[-1])
```

Line by line:

- `sorted(...)` puts latencies from smallest to largest.
- `percentile(values, p)` finds the position for percentage `p`. `math.ceil` rounds up to the next whole number. Minus 1 because Python lists start at index 0.
- p50 picks the middle area. p95 picks near the slow end.

Exact output:

```text
sorted: [10, 11, 12, 13, 14, 15, 16, 18, 20, 42]
p50: 14
p95: 42
max: 42
```

Read the lesson in these numbers:
p50 is 14 ms. Typical request: fast.
p95 is 42 ms. The slow tail is 3 times slower.
An average would be about 17 ms and would hide the 42.
Users feel the tail. Report p95.

With only 10 values, p95 lands on the maximum. That is normal for tiny samples.
With 50 or 100 requests, p95 becomes more meaningful.
You will send 50 requests in the exercise.

## 3. Your turn

Work inside `project/` for all steps.
Run each step. Check the output. Then go to the next step.

### Step 1 — Write the measurement script (~60 minutes)

Create `scripts/measure_latency.py`.
If the `scripts/` folder does not exist, create it with `mkdir -p scripts`.

The script uses only Python's built-in library. No new installs.
**urllib** is the built-in library for HTTP requests.

```python
"""Measure /predict latency: warm-up, then N timed requests."""

import json
import math
import time
import urllib.request

URL = "http://127.0.0.1:8000/predict"
PAYLOAD = {
    "tenure_months": 7,
    "monthly_charges": 60.6,
    "support_tickets": 2,
    "late_payments": 1,
    "usage_hours": 49.8,
    "contract_type": "two_year",
}


def percentile(values, p):
    ordered = sorted(values)
    index = math.ceil(p / 100 * len(ordered)) - 1
    return ordered[index]


def send_one() -> float:
    data = json.dumps(PAYLOAD).encode()
    request = urllib.request.Request(
        URL, data=data, headers={"Content-Type": "application/json"}
    )
    start = time.perf_counter()
    with urllib.request.urlopen(request) as response:
        response.read()
    return (time.perf_counter() - start) * 1000


def main() -> None:
    for _ in range(5):
        send_one()  # warm-up, not counted

    latencies = [send_one() for _ in range(50)]
    print(f"requests: {len(latencies)}")
    print(f"p50 ms: {percentile(latencies, 50):.1f}")
    print(f"p95 ms: {percentile(latencies, 95):.1f}")
    print(f"max ms: {max(latencies):.1f}")
    print(f"mean ms: {sum(latencies) / len(latencies):.1f}")


if __name__ == "__main__":
    main()
```

Line by line, the new parts:

- `json.dumps(PAYLOAD).encode()` turns the dictionary into JSON bytes. HTTP sends bytes.
- `urllib.request.Request(...)` builds a POST request with JSON content type, like your `curl -d` commands.
- `send_one()` times one full request: send, wait, read the answer. It returns milliseconds.
- Warm-up loop: 5 requests, results thrown away.
- Then 50 timed requests, one after another. This measures single-user latency. It does not measure many users at once. Know the limit of your measurement.

### Step 2 — Measure the local API (~30 minutes)

Terminal 1, start the API:

```bash
PYTHONPATH=src uvicorn churn_platform.api:app --host 127.0.0.1 --port 8000
```

Terminal 2, run the measurement:

```bash
python scripts/measure_latency.py
```

Expected output shape (your values will differ):

```text
requests: 50
p50 ms: 6.2
p95 ms: 11.8
max ms: 15.4
mean ms: 6.9
```

Run it a second time. Numbers move a little. That is normal.
Record the second run in your notes table (Step 4).

Also check the server terminal: you should see 55 structured log lines from Day 20 (5 warm-up + 50 timed), each with its own `latency_ms`.
Compare: log latency is model time inside the server. Script latency is full request time. Script numbers are a bit larger. The difference is network and HTTP overhead. **Overhead** means extra cost beyond the main work.

Stop the API with `Ctrl+C`.

### Step 3 — Measure the container (~60 minutes)

Now the same measurement against Docker.
Start Colima small, run the container with its memory limit:

```bash
colima start --cpu 2 --memory 3 --disk 20
docker build -t churn-api:current .
docker run --rm -d -p 8000:8000 --memory=1g --name churn-api churn-api:current
```

Wait a few seconds. Confirm health:

```bash
curl http://127.0.0.1:8000/health
```

Measure:

```bash
python scripts/measure_latency.py
```

Expected output shape: same four lines. Values are usually a bit higher than local, because requests cross into the container. A small difference is normal. A huge difference means a problem, for example the machine is swapping. **Swapping** means RAM is full and the Mac uses disk as slow extra memory. If you see that, close other programs and measure again.

Measure container memory and CPU:

```bash
docker stats --no-stream churn-api
```

`docker stats` shows live resource usage. `--no-stream` means: print one snapshot and exit.
Expected output shape: a table with container name, CPU %, memory usage like `180MiB / 1GiB`, and network numbers.
Your values will differ. Record memory usage and CPU %.

Also record image size:

```bash
docker images churn-api
```

Stop everything and free the RAM:

```bash
docker stop churn-api
colima stop
```

### Step 4 — Write the baseline table (~30 minutes)

Create `notes/week3-measurements.md`:

```markdown
# Week 3 measurements (MacBook Air M1, 8GB)

| Setup | p50 ms | p95 ms | max ms | Memory | Notes |
|---|---|---|---|---|---|
| Local API (uvicorn) |  |  |  | n/a | 50 requests, 5 warm-up |
| Docker container (1g limit) |  |  |  |  | Colima 2 CPU / 3GB |

Image size: churn-api:current = ___ MB

Conclusions:
- 
- 
```

Fill in your real numbers.
Write two conclusions. Examples of the shape:
"Container p95 is close to local p95, so Docker overhead is small for this model."
"Container uses about ___ MiB, well under the 1g limit, so the limit is safe."
Your conclusions must match your numbers. Do not copy the examples as facts.

### Step 5 — Week 3 review (~90 minutes)

Answer these in `notes/week3-review.md`, in simple sentences, without looking at the lessons first.
Then check the lessons and fix your answers.

1. Day 15: Why load the model once? What does Pydantic protect?
2. Day 16: Image vs container. Why `--host 0.0.0.0` in Docker? What does arm64 mean for your image?
3. Day 17: Workflow, job, step. Why does lint run before tests and build?
4. Day 18: What is a gate? Why pin versions? What is rollback, exactly? Canary vs shadow?
5. Day 19: Batch or real-time for a nightly campaign? For a support call? Why?
6. Day 20: Which five fields do you log per prediction? What do you never log? Why p95?
7. Day 21: What are your p50 and p95, local and container? Is the 1g memory limit safe?

These answers are interview practice. Short, correct, in your own words.

### Step 6 — Checkpoint (~30 minutes)

Run the full Week 3 checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

All Week 3 checks should pass now.
If one fails, the message names the day. Go back to that day's lesson and fix it.

Then open the checkpoint list: [../../CHECKPOINTS.md](../../CHECKPOINTS.md).
Find the Day 21 checkpoint. It lists exactly which files to submit for checking.
Typical Week 3 checkpoint files are: `src/churn_platform/api.py`, `Dockerfile`, `.github/workflows/ci.yml`, `src/churn_platform/gate.py`, `src/churn_platform/batch_score.py`, and `notes/week3-measurements.md`.
Submit what CHECKPOINTS.md asks for. That file is the source of truth.

Final RAM check: no server running, no container running, Colima stopped.
Your Mac should feel normal again.

## 4. Check yourself

- `scripts/measure_latency.py` sends 5 warm-up and 50 timed requests and prints p50, p95, max, mean.
- You measured both local API and container, one at a time, never together.
- `docker stats --no-stream` gave you container memory and CPU numbers.
- `notes/week3-measurements.md` has your real numbers and two conclusions that match them.
- `notes/week3-review.md` answers all seven review questions.
- `python checks/run_checks.py --week 3` passes.
- Everything is stopped. RAM is free.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If the script fails with `Connection refused`, the API or container is not running, or it is still starting. Check `/health` with `curl` first. Measure only after health answers.

If latencies are huge (hundreds of ms) or vary wildly, your Mac is probably busy or swapping. Close heavy programs, confirm Colima limits are `--cpu 2 --memory 3`, and measure again. Report the calm-machine numbers as baseline, and note the busy-machine effect.

If p95 equals max, that can be correct with 50 requests when the slowest requests cluster. It is not automatically a bug. Check the sorted idea from the worked example.

If `docker stats` shows memory near the 1g limit, do not raise the limit blindly. First check for a memory leak or an oversized model. For this logistic model, usage should be far below 1g.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"I measure p50 and p95 latency with warm-up requests, compare local and container performance, and check container memory against its limit before calling a service production-ready."

## Done when

- [ ] `scripts/measure_latency.py` works with warm-up and percentiles
- [ ] Local and container latency measured and recorded
- [ ] Container memory and image size recorded
- [ ] Baseline table has two conclusions matching your numbers
- [ ] Week 3 review answers written
- [ ] `python checks/run_checks.py --week 3` passes
- [ ] Day 21 checkpoint files identified in CHECKPOINTS.md and ready to submit
- [ ] Server, container, and Colima all stopped
