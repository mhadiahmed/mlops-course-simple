# Solutions — attempt first

Rules:

1. Read the lesson idea and worked example.
2. Do your turn. Run your code after each small step.
3. Stuck? Open the Hint in the lesson. Try 20 more minutes.
4. Only then open `answers.md` for that lesson.
5. Read the answer. Close it. Write the code yourself.
   Do not copy-paste the solution into your project.
   In an interview, you must explain your own code.

`solution_core.py` is a working reference for the core system:
data validation, splits, pipeline, evaluation, drift (PSI).
Run it from the `project/` folder:

```bash
python ../solutions/solution_core.py data/churn.csv
```

Expected metrics (validation): accuracy about 0.793,
precision about 0.664, recall about 0.348,
F1 about 0.457, ROC-AUC about 0.773.
