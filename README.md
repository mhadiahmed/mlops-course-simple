# Churn Prediction Platform

A customer churn prediction project built with a platform-engineering mindset:
the model is only one part. Around it sit a data contract, reproducible
training, experiment tracking, a model registry with promotion criteria and
rollback, and tests that guard the machinery.

Built by a senior software / DevOps engineer moving into MLOps and ML
platform work. The dataset is synthetic (5,000 customers, 24.96% churn),
generated for this project.

## Results (validation set, 1,000 customers)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Dummy baseline (nobody churns) | 0.750 | 0.000 | 0.000 | 0.000 | 0.500 |
| Logistic regression | 0.793 | 0.664 | 0.348 | 0.457 | 0.773 |
| Random forest (unlimited depth) | 0.767 | 0.556 | 0.336 | 0.419 | 0.734 |

Accuracy alone is misleading here: the dummy model reaches 75% while
catching zero churners. Logistic regression was promoted to `champion`
because it has the best validation ROC-AUC and no large train/validation
gap. The unlimited random forest memorized the training data
(train accuracy 1.000, validation 0.767) — overfitting.

The decision threshold is a business choice, not a model property. At
threshold 0.5 the model flags 131 customers with 66.4% precision; at 0.3
it flags 370, recall rises to 66.4%, and precision falls to 44.9%. Which
point is right depends on the cost of a retention offer.

## What is in here

- `src/churn_platform/config.py` — paths, columns, ranges, settings in one place
- `src/churn_platform/data.py` — data contract validation and the seeded,
  stratified 60/20/20 train/validation/test split
- `src/churn_platform/features.py` — preprocessing pipeline
  (scaling + one-hot) packaged with the classifier, so training and
  serving prepare data identically
- `src/churn_platform/evaluate.py` — accuracy, precision, recall, F1, ROC-AUC
- `src/churn_platform/train.py` — load, validate, split, train, evaluate
- `tests/` — data-contract tests (bad data must fail loudly) and training
  smoke tests (predictions are 0/1, probabilities stay in [0, 1])
- `notes/` — day-by-day learning notes, in my own words
- `data/churn.csv` — the synthetic dataset

Experiment tracking and the model registry run on MLflow: parameters,
metrics, and artifacts per run; registered model versions; a `champion`
alias; promotion checked against criteria written before seeing the
candidate's scores; rollback by moving the alias back.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=src python -m churn_platform.train
PYTHONPATH=src pytest -q
```

Expected validation output:

```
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

## Status and roadmap

Done: exploration, baseline, model comparison, leakage/overfitting
analysis, project structure, data contract, MLflow tracking, model
registry with promotion and rollback, pytest suite.

Next: FastAPI serving, Docker, CI/CD with GitHub Actions, observability,
drift detection, and retraining guardrails.

## Branches

- `main` — the clean project, ready to clone and run
- `progress` — the full learning journey, including daily exercises
