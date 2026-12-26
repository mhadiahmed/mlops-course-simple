# MLOps Course — Simple and Practical

A 30-day, DevOps-leaning MLOps / ML Platform course built around one
project: a customer churn prediction platform.

For a senior software engineer with some DevOps and Python experience,
and no pandas, NumPy, or ML background yet. Every lesson follows the same
shape: the idea in simple words, a worked example, a hands-on exercise,
expected output, a hint, and a self-check.

## Branches

- `main` — the fresh course, ready for anyone to start from zero
- `progress` — the completed work: exercises, notes, and the built project

Both branches have the same structure:

```
lessons/      Day 0 primer through Day 30
project/      the churn platform you build step by step
solutions/    reference answers, so you can check your work
GLOSSARY.md
CHECKPOINTS.md
```

## The project

The model is only one part. Around it sit a data contract, reproducible
training, experiment tracking, a model registry with promotion criteria
and rollback, tests, serving, Docker, CI/CD, observability, and drift
detection.

Validation results from the completed work (1,000 customers):

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Dummy baseline (nobody churns) | 0.750 | 0.000 | 0.000 | 0.000 | 0.500 |
| Logistic regression | 0.793 | 0.664 | 0.348 | 0.457 | 0.773 |
| Random forest (unlimited depth) | 0.767 | 0.556 | 0.336 | 0.419 | 0.734 |

Accuracy alone is misleading: the dummy model reaches 75% while catching
zero churners.

## Start

1. Read the Day 0 primer in `lessons/primer/`.
2. Work inside `project/` for all commands.
3. One lesson per day, exercise first, then check yourself against
   `solutions/`.

```bash
cd project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m churn_platform.train
PYTHONPATH=src pytest -q
```

## Course map

- Week 1: practical ML — data, splits, baseline, first models, metrics
- Week 2: production ML code — leakage, structure, data contract,
  MLflow tracking and registry, pytest
- Week 3: serving and CI/CD — FastAPI, Docker, GitHub Actions, rollback,
  batch scoring, observability
- Week 4: platform — Kubernetes, Terraform, cloud mapping,
  orchestration, drift, retraining, security and cost
- Days 29–30: portfolio, resume, interview drills, applications
