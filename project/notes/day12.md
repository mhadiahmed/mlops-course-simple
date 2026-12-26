# Day 12: Reproducibility and MLflow Tracking

1. What four things control your training result?
   Data, code, seed, and library versions.

2. Why pin versions with ==?
   == means exactly this version, no other.
   Pinning keeps the result repeatable and stops a library
   update from breaking working code.
   Example from today: unpinned MLflow updated and blocked
   the file store my lesson uses.

3. What is the difference between a parameter and a metric?
   A parameter is a setting I pass to the run before training,
   like model_type and random_state.
   A metric is an output measured after training,
   like validation accuracy and ROC-AUC.

4. What is an artifact? Give your example from today.
   An artifact is a file saved with the run.
   My example today is day12_metrics.txt, saved in the local
   tracking store and opened from the MLflow UI.
   Later the store is usually a database, not local files.

5. Why do you stop the MLflow UI when you finish?
   To save RAM on my Mac. I run it only when I need to
   look at runs.
