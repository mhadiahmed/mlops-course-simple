# Glossary — new words in simple English

Read this when a word is new. Lessons also define words at first use.

## Data words

- **DataFrame** — a table in code. Rows and columns. Like Excel.
- **Series** — one column of a table.
- **Row** — one record. Here, one customer.
- **Column** — one fact about every record. Example: `tenure_months`.
- **Feature** — a fact the model uses to predict.
  Example: support tickets, monthly charges.
- **Label** — the answer we want to predict. Here: `churned` (1 = left, 0 = stayed).
- **Identifier** — a name or ID for a record. Example: `customer_id`.
  It is not a feature. The model must not learn from it.
- **Schema** — the list of columns and their types. A contract for data.
- **Missing value** — an empty cell. Pandas calls it `NaN`.
- **Data contract** — rules data must follow. If a rule breaks, stop.
- **Data leakage** — the model sees information it will not have
  in real life. Its score looks good. It fails in production.
- **Drift** — new data looks different from training data.
  Data drift: the inputs change. Concept drift: the relationship changes.

## Model words

- **Model** — a program that learned patterns from old data.
  It uses the patterns to predict new cases.
- **Training** — the model learns from data with known labels.
- **Fit** — train the model. `model.fit(X, y)`.
- **Predict** — use the trained model on new data.
- **Probability** — a number from 0 to 1. Here: chance of churn.
  0.73 means about 73% chance.
- **Threshold** — the cut-off probability for a yes decision.
  At 0.5, probability 0.49 means "no". At 0.3, it means "yes".
- **Baseline** — the simplest possible model. A real model must beat it.
- **Dummy model** — a baseline that learns nothing.
  Example: always predict "no churn".
- **Logistic regression** — a model that makes a weighted score
  from features, then turns the score into a probability.
- **Random forest** — many decision trees vote. The majority wins.
- **Decision tree** — a model that asks yes/no questions in a tree shape.
- **Overfitting** — the model memorizes training data.
  It does badly on new data. Like memorizing exam answers.
- **Underfitting** — the model is too simple. It misses real patterns.
- **Preprocessing** — prepare data before the model.
  Example: scale numbers, turn text into numbers.
- **Scaling** — put numbers on a similar size range.
- **One-hot encoding** — turn a text category into 0/1 columns.
  Example: `contract_type` becomes three columns.
- **Pipeline** — preprocessing + model in one object.
  Same steps in training and serving. No mismatch.
- **Training/serving skew** — training and serving prepare data
  in different ways. The model sees strange inputs in production.

## Measuring words

- **Train / validation / test split** — divide data into three parts.
  Train: learn. Validation: compare and tune. Test: final honest check, once.
- **Stratify** — keep the same label balance in every split.
- **Seed / random_state** — a fixed number for random choices.
  Same seed, same result. This makes work reproducible.
- **Accuracy** — percent of predictions that are correct.
  It can lie when classes are not balanced.
- **Precision** — of customers we flagged, how many really churned?
- **Recall** — of customers who really churned, how many did we catch?
- **F1** — one number that balances precision and recall.
- **Confusion matrix** — a table of right and wrong predictions,
  split by class. Shows false alarms and misses.
- **False positive / false alarm** — we said churn, customer stayed.
- **False negative / miss** — we said stay, customer churned.
- **ROC-AUC** — how well the model ranks churners above non-churners.
  0.5 = random guessing. 1.0 = perfect ranking.
- **PSI** — Population Stability Index. One number for drift.
  Small = similar data. Large = different data. Investigate.

## Platform words

- **Reproducibility** — same data + same code + same seed = same result.
- **Experiment tracking** — record every training run:
  settings, metrics, files. MLflow does this.
- **Run** — one training attempt, recorded.
- **Artifact** — a file produced by a run. Example: the model file.
- **Model registry** — a catalog of model versions.
  Like a release catalog for software.
- **Promotion** — move a model version to production use.
- **Rollback** — go back to the previous good version.
- **Serving** — other software can ask the model for predictions.
- **API / endpoint** — a URL other software calls. Example: `POST /predict`.
- **Batch inference** — predict many rows at once from a file.
- **Real-time inference** — predict one request now, answer fast.
- **Latency** — how long one prediction takes.
- **Container / image** — a packaged app with its environment.
  Image = the package. Container = a running copy.
- **CI** — Continuous Integration. Automatic tests on every push.
- **CD** — Continuous Delivery/Deployment. Automatic release steps.
- **Gate** — a check that must pass before release.
  Example: recall must be at least 0.30.
- **Canary** — send a small part of traffic to the new version first.
- **Shadow deployment** — new version predicts, but users see old answers.
  You compare safely.
- **Observability** — logs, metrics, and health checks.
  You can see what the system is doing.
- **Orchestration** — run pipeline steps in order, on a schedule,
  with clear failure handling.
- **Retraining** — train again on newer data. With guardrails:
  never auto-promote a worse model.
- **IaC (Infrastructure as Code)** — define servers/resources in files.
  Terraform does this. Review changes like code.
- **Kubernetes** — runs containers on a cluster of machines.
  Pod = running container unit. Deployment = desired copies.
  Service = stable network name. Replica = one copy.
