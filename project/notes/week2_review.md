Week 2 Notes

Day 8 — Leakage, overfitting, underfitting
Leakage means the model sees future information it will not have when predicting, like a student who saw the exam before sitting it. The leaked model scored 1.000 on everything. Overfitting means the model memorized the training data: very high training score, much lower validation score. Underfitting means the model learned too little and scores badly on both. The dummy model is the example: 75% accuracy but recall 0, it catches nobody.

Day 9 — Logistic regression vs random forest
Logistic regression won on validation ROC-AUC: 0.773 against the random forest's 0.734. The unlimited forest memorized the training data (train 1.000, validation 0.767), which is overfitting. Logistic regression has no big train/validation gap, so it sits near the sweet spot. Its recall is still low at 0.348, which is a weakness, not the reason it won.

Day 10 — The five modules

config.py: paths, column names, and shared settings in one place.
data.py: loads the data, validates it, and splits it into train/validation/test.
features.py: builds the preprocessor (scaler + one-hot encoder) and combines it with a classifier into a pipeline.
evaluate.py: evaluates a trained model and returns the metrics dictionary.
train.py: joins everything together — load, split, train, evaluate, print.
Day 11 — Data contract
The contract checks the shape of the data: expected columns, types, value ranges, and allowed values. It is an agreement between the code and whoever produces the data. If the data breaks the agreement, loading stops and raises an error loudly, before training, instead of silently training on bad data. It checks shape, not truth: a wrong value inside the allowed range still passes.

Day 12 — Reproducibility and tracking
Four things control the training result: data, code, seed, and library versions. Pinning versions with == keeps results repeatable and stops a library update from breaking working code. MLflow tracking saves, for each run, the parameters (inputs before training), the metrics (results after training), and artifacts (files saved with the run).

Day 13 — Registry
A model version is an immutable saved copy of a trained model; a new version is not always better. Registration saves a version, promotion chooses one. The champion alias is a pointer to the selected version, and code loads champion, not a version number. Promotion is the decision to move that pointer, checked against criteria written before seeing the candidate's scores. Rollback moves the pointer back to an older version when the new one proves bad in production — no retraining, the old version still exists unchanged.

Day 14 — Tests
My 10 tests protect two things. The data-contract tests prove bad data is stopped loudly: missing column, bad label, negative tenure, unknown contract. The training smoke tests prove training runs and produces sane output: predictions are only 0 or 1, probabilities stay between 0 and 1. They check the machinery works, not that the model is good — quality is the promotion criteria's job.

Honest sentence
The platform is still missing a lot: the model is not exported yet, and there is no API, no serving infrastructure, and no automated pipeline around it.
