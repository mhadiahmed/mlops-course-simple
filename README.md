# MLOps Course — Simple and Practical

**By مهدي (Mahdi Ahmed Abdallah)** — senior software / DevOps engineer moving into MLOps and ML platform engineering.

For مهدي. Senior software engineer. Some DevOps. Python experience.
No pandas or NumPy experience yet. No ML work experience yet.

Goal: MLOps / ML Platform Engineer job.
This is a DevOps-leaning role. It is not an ML modeling role.
Time: about 30 days. Pace: 6 or more hours per day.

You build one project: a **customer churn prediction platform**.
Churn means: a customer leaves the company.
The model predicts: will this customer leave?

## How this course works

Every lesson has the same shape:

1. **The idea** — read this first. One concept. Simple words.
2. **Worked example** — complete code with output. Read it line by line.
   The example is different from your exercise.
   It teaches the pattern. It is not the answer.
3. **Your turn** — you write the code. Small steps.
   Run your code after each small step.
4. **Check yourself** — compare with the expected output.
5. **Hint** — open only if you are stuck.
6. **Say it simply** — one sentence for interviews. Say it out loud.

Do not copy code before you read the idea and the example.
Copying without understanding will fail you in interviews.

## Start here

### Step 1: Unzip and open a terminal

Put the unzipped folder where you keep your projects.
Open Terminal. Go to the `project` folder:

```bash
cd mlops-course-v2-simple/project
```

All commands in this course run from the `project` folder.
Unless a lesson says a different folder.

### Step 2: Set up Python (one time only)

Your Mac: MacBook Air M1, 250GB storage, 8GB RAM.
Everything in this course is light. It runs on your Mac.

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Notes:

- Use Python 3.11 or 3.12 if you can.
- `.venv` is a private Python environment for this project.
  It does not change the rest of your Mac.
- When `.venv` is active, your terminal prompt shows `(.venv)`.
- Every new terminal: run `source .venv/bin/activate` again.
- Install extra files only when a lesson says so:
  - Day 12: `pip install -r requirements-tracking.txt` (MLflow)
  - Day 15: `pip install -r requirements-serving.txt` (FastAPI)

### Step 3: Do Day 0 first

Day 0 is in `lessons/primer/`. It has 4 short parts.
It teaches pandas and NumPy from zero.
Do not skip it. Day 1 uses these skills.

Then do Day 1 to Day 30 in order. Do not jump ahead.
Each lesson uses only ideas from earlier lessons.

## Daily rhythm (6 hours)

- 1 hour: read the idea and worked example. Write notes in your words.
- 3.5 hours: your turn. Write code. Run it after each small step.
- 1 hour: check yourself. Fix failures. Say the interview sentence out loud.
- 0.5 hour: review yesterday. Write tomorrow's first task.

## Protect your 8GB RAM

- Run one heavy thing at a time.
  MLflow UI **or** Docker **or** Kubernetes. Not all three.
- Close browser tabs during Docker builds.
- Docker: Colima is lighter than Docker Desktop on Apple Silicon.
  Day 16 explains it. `colima start --cpu 2 --memory 3 --disk 20`
- Kubernetes on Day 22 is optional and temporary.
  Use 1 replica. Delete the cluster after practice.
- No LLM fine-tuning. No Ray. No local Airflow or Kubeflow.
  They are too heavy for this Mac and not needed for your goal.

## If you are stuck

Follow this order. Do not skip steps.

1. Read the error message slowly. It usually names the problem.
2. Check: are you in the `project` folder? Is `(.venv)` active?
3. Re-read the worked example. Compare your code line by line.
4. Open the **Hint** in the lesson. Try again for 20 minutes.
5. Open `solutions/answers.md` for that lesson only.
   Read the answer. Close it. Write the code yourself.
6. Still stuck after 1 hour? Send Abbass:
   the lesson number, your code, and the full error message.

Being stuck for a short time is normal. It is how you learn.
Being stuck for a whole day is not useful. Ask.

## Checkpoints

You do not send work every day.
You send work only at weekly checkpoints.
See `CHECKPOINTS.md` for the exact files.

Local self-checks tell you if you are on track:

```bash
python checks/run_checks.py --week 1
```

Use `--week 2`, `--week 3`, `--week 4` later.
A FAIL line tells you exactly what is missing.

## Course map

- **Day 0 (primer, 4 parts):** pandas and NumPy from zero.
- **Week 1 (Days 1–7):** practical ML.
  Explore data. Features and labels. Splits. Dummy baseline.
  First model. Pipelines. Metrics and thresholds.
- **Week 2 (Days 8–14):** production ML code.
  Leakage. Overfitting. Random forest. Project structure.
  Data validation. Reproducibility. MLflow. Registry. Tests.
- **Week 3 (Days 15–21):** serving and CI/CD.
  FastAPI. Docker. GitHub Actions. Rollback.
  Batch vs real-time. Observability. Latency.
- **Week 4 (Days 22–28):** platform.
  Kubernetes (light, optional). Terraform. One cloud.
  Orchestration. Drift. Retraining. Security and cost.
- **Days 29–30:** portfolio, resume, interview practice, applications.

## Folders

- `lessons/` — read one lesson per day, in order.
- `project/` — your code. You complete it lesson by lesson.
- `project/exercises/` — small exercise files you write.
- `project/notes/` — your notes, in your own words.
- `project/checks/` — self-check script.
- `solutions/` — answers. Attempt first. No exceptions.
- `GLOSSARY.md` — every new word, defined simply.
- `CHECKPOINTS.md` — exactly what to send Abbass, and when.

## Branches

- `main` — the fresh course, ready for anyone to start
- `progress` — مهدي's own completed work, exercises, and notes
