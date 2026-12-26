# Answers — attempt first, then check here

Read only the lesson you are stuck on.
Then close this file and write the code yourself.

## Day 0 primer — key values

- Shape: `(5000, 8)` — 5,000 customers, 8 columns.
- Mean monthly charges: about `70.48`.
- Mean tenure: about `36.41` months.
- Contract counts: month_to_month `2775`, one_year `1471`, two_year `754`.
- Churn rate: `df["churned"].mean()` is about `0.2496`.
  Mean of a 0/1 column = rate. About 25% churned.
  Total churners: `1248`.
- Filtering examples: support_tickets >= 3 → `600` rows.
  late_payments >= 2 → `624` rows. tenure_months > 24 → `3312` rows.
- Missing values: `0` in every column.
- Churn rate by contract:
  month_to_month about `0.325`, one_year about `0.192`,
  two_year about `0.085`.
  Month-to-month customers churn about 4 times more than two-year.
- NumPy: an array is like a Python list, but math works on all
  values at once. Same seed = same random numbers.

## Week 1 — key values

- Day 2: features are all columns except `churned` (label)
  and `customer_id` (identifier). `X` shape `(5000, 6)`, `y` shape `(5000,)`.
- Day 3: split sizes train `3000`, validation `1000`, test `1000`.
  Churn rate stays near 25% in each split because of `stratify`.
  Same `random_state=42` = same split every run.
- Day 4: dummy model accuracy `75.0%`, churn recall `0`.
  It predicts "no churn" for everyone. 750 of 1000 validation
  customers stayed, so accuracy looks good. It catches 0 churners.
  Accuracy can lie when classes are not balanced.
- Day 5: logistic regression, numeric columns only.
  Accuracy about `76.7%`, precision about `58.9%`,
  recall about `22.4%`, ROC-AUC about `0.754`.
  Better than dummy, but contract_type is missing.
- Day 6: full pipeline with scaling + one-hot encoding.
  Accuracy about `79.3%`, precision about `66.4%`,
  recall about `34.8%`, F1 about `0.457`, ROC-AUC about `0.773`.
  Confusion matrix `[[706, 44], [163, 87]]`.
- Day 7: thresholds on validation data:
  - 0.5: flagged 131, accuracy 79.3%, precision 66.4%, recall 34.8%
  - 0.4: flagged 228, accuracy 76.6%, precision 53.5%, recall 48.8%
  - 0.3: flagged 370, accuracy 71.2%, precision 44.9%, recall 66.4%
  - 0.2: flagged 531, accuracy 62.7%, precision 38.4%, recall 81.6%
  Lower threshold: catch more churners, more false alarms.
  Cheap retention offer → lower threshold can be right.
  Expensive offer → higher threshold protects precision.

## Week 2 — key ideas

- Day 8: leakage = information from the future, or the label itself,
  inside the features. Overfitting = memorize train, fail on new data.
- Day 9: random forest (300 trees, seed 42) on the same split:
  accuracy about `76.6%`, precision about `55.3%`,
  recall about `33.2%`, ROC-AUC about `0.734`.
  Logistic regression is better here. A fancier model is not
  automatically a better model. Compare on validation, same split.
- Day 10: config in one place, modules not one big script,
  train only on training data, save model with joblib.
- Day 11: validation must reject: missing column, duplicate ID,
  missing or negative numeric value, unknown contract_type,
  churned value outside {0, 1}. See `solution_core.py`.
- Day 12: record seed, package versions, data hash, parameters,
  metrics for every run. MLflow run = one recorded attempt.
- Day 13: promote only if validation metrics pass your gate.
  Keep the previous version. Rollback = promote the old version back.
- Day 14: tests must cover good data accepted, bad data rejected,
  and a training smoke test on a small sample.

## Week 3 — key ideas

- Day 15: `/health` returns a small JSON like `{"status": "ok"}`.
  `/predict` takes customer facts, returns probability + decision.
  Load the model once at startup. Validate input shape and types.
- Day 16: small image, memory limit, Colima with 2 CPU / 3GB on M1.
  Stop the container after practice to free RAM.
- Day 17: CI runs lint + tests + build on every push.
  A red run blocks merge. That is the point.
- Day 18: CD gate = metric check before deploy.
  Rollback plan written before you need it.
- Day 19: batch = many rows, scheduled, cheap per row.
  Real-time = one request, fast answer, more infrastructure.
- Day 20: log time, model version, probability, latency.
  Never log sensitive personal data.
- Day 21: measure, do not guess. Report median latency and memory.

## Week 4 — key ideas

- Day 22: Kubernetes is optional practice here. 1 replica.
  Delete the cluster after. Your Mac has 8GB RAM.
- Day 23: Terraform plan before apply. State is sensitive.
  Never commit secrets. No cloud spend is required in this course.
- Day 24: map local parts to cloud parts:
  registry → model registry service, serving → endpoint service,
  pipeline → managed pipeline service. Watch idle costs.
- Day 25: orchestration = ordered steps + schedule + clear failures.
  Stop the pipeline if validation or the metric gate fails.
- Day 26: PSI near 0 = similar data. PSI above about 0.2 = investigate.
  See `solution_core.py` for a working PSI function.
- Day 27: retrain on a schedule or drift trigger.
  Never auto-promote a model with worse validation metrics.
- Day 28: secrets outside code, least privilege, delete idle resources.

## Days 29–30 — key ideas

- Portfolio story: problem → system → decisions → trade-offs → results.
- Resume bullets: action + technology + measured result.
- Interview answer shape: define simply, give your project example,
  name the trade-off, say how you would monitor it.
