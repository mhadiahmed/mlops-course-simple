# Day 17 — CI with GitHub Actions

**Time:** ~6 hours · **You need:** Day 15 (API), Day 16 (Dockerfile), pytest basics from Week 2, basic Git (commit, push).

## 1. The idea

Today your code checks itself, automatically, on every push.
You push code. A computer in the cloud runs your tests.
If a test fails, you see a red mark. You fix it before anyone else uses the code.

New words first.

- **CI**: short for Continuous Integration. It means: every code change is checked automatically. Checks include lint, tests, and a build.
- **Lint**: automatic checking of code style and simple mistakes. Example: an unused import. A lint tool finds it without running your program. Today you use a tool called **Ruff**. Ruff is a fast Python lint tool.
- **GitHub Actions**: GitHub's system for running automatic jobs. It reads a YAML file from your repository and runs it on GitHub's computers.
- **Workflow**: one YAML file that describes automatic work. Example: "on every push, run lint and tests".
- **Job**: one group of work inside a workflow. A job runs on one computer. Example job: `test`.
- **Step**: one action inside a job. Example step: "run pytest". Steps run in order.
- **Runner**: the computer GitHub gives you for a job. `ubuntu-latest` means a recent Ubuntu Linux computer.
- **YAML**: a text format for configuration. Indentation (spaces at line start) shows structure. Two spaces per level is the common style. Tabs are not allowed in YAML.
- **Trigger**: the event that starts a workflow. Example: a push to GitHub.

DevOps analogy: CI is a gate guard at the door of your repository.
Every change must show its papers: lint clean, tests green, image builds.
No papers, no entry.

Why does this matter for MLOps?
Because model code is still code.
A broken feature function can silently ruin predictions.
CI catches the break on the push, not in production.

RAM note: CI runs on GitHub's computers, not your Mac.
Your Mac only pushes code. This is good for your 8GB RAM.
But one warning: do not start Colima today unless you need it.
Today's Docker build happens in CI, not on your Mac.

## 2. Worked example

This tiny workflow only prints a message. It has no tests.
Your exercise later will write the real CI workflow.

```yaml
# .github/workflows/hello.yml
name: Hello

on:
  push:

jobs:
  say-hello:
    runs-on: ubuntu-latest
    steps:
      - name: Print a message
        run: echo "Hello from CI"
```

Line by line:

- `name: Hello` — the workflow name. You see it in the GitHub web page.
- `on:` — the trigger section.
- `push:` — run this workflow when code is pushed. The empty value means: any push.
- `jobs:` — the list of jobs.
- `say-hello:` — the name of the one job. You choose this name.
- `runs-on: ubuntu-latest` — run this job on an Ubuntu computer.
- `steps:` — the list of steps in this job. Each step starts with `-`.
- `- name: Print a message` — a human-readable name for the step.
- `run: echo "Hello from CI"` — the shell command for this step.

Notice the indentation.
`jobs` is at the left edge.
`say-hello` is indented 2 spaces. It belongs to `jobs`.
`runs-on` is indented 4 spaces. It belongs to `say-hello`.
Indentation is structure in YAML. Wrong spaces, broken workflow.

One more idea: **actions**.
An action is a ready-made step written by someone else.
You use it with `uses:` instead of `run:`.
Example: `uses: actions/checkout@v7` downloads your code onto the runner.
Without checkout, the runner has an empty computer. Your code is not there.
`@v4` is the version of the action. Always write a version. Never use a floating "latest".

## 3. Your turn

Work inside `project/` for all steps.
Your project must be a Git repository pushed to GitHub.
If it is not yet, create a repository on GitHub and push `project/` as the repository root.
The workflow file must live at `.github/workflows/ci.yml` in the repository root.
GitHub only looks in that exact folder.

Important: CI needs your model file to build the Docker image (Day 16 Dockerfile copies `models/`).
In this course the model file is small. Commit it.
In a real team, you would not commit a large model. CI would download it from the MLflow registry instead.
Know the difference. Say it in interviews.

### Step 1 — Make lint and tests pass locally first (~60 minutes)

CI should never surprise you. Run the same checks on your Mac first.

Install Ruff in your virtual environment:

```bash
pip install ruff
```

Run lint on your code:

```bash
ruff check src tests
```

Expected output shape: `All checks passed!` — or a list of problems with file names and line numbers.
Fix each problem. Common ones: unused imports. Delete them.

Run your tests:

```bash
PYTHONPATH=src pytest -q
```

`-q` means quiet: short output.
Expected output shape: a line like `5 passed in 1.23s`. Your numbers will differ.
Fix failures now, on your Mac. It is faster than fixing them in CI.

### Step 2 — Create the workflow folder (~10 minutes)

```bash
mkdir -p .github/workflows
```

### Step 3 — Write ci.yml (~60 minutes)

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Download the code
        uses: actions/checkout@v7

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Install libraries
        run: |
          pip install -r requirements-serving.txt
          pip install pytest ruff

      - name: Lint
        run: ruff check src tests

      - name: Run tests
        run: PYTHONPATH=src pytest -q

      - name: Build the Docker image
        run: docker build -t churn-api:ci .
```

Now read every line. This is the core of today.

- `name: CI` — workflow name in the GitHub page.
- `on:` — triggers.
- `push:` — run on every push.
- `pull_request:` — also run when a pull request opens or changes. A **pull request** is a request to merge your branch into another branch, with review.
- `jobs:` — one job today.
- `test:` — the job name.
- `runs-on: ubuntu-latest` — Ubuntu runner. Note: this runner is amd64, not arm64. The image built here is an amd64 image. That is fine. CI only checks that the build works. It does not run your Mac image.
- `steps:` — six steps, in order. If one step fails, later steps do not run, and the job is marked failed.
- `uses: actions/checkout@v7` — download your repository code onto the runner.
- `uses: actions/setup-python@v7` with `with: python-version: "3.12"` — install Python 3.12. `with:` gives settings to the action. The quotes keep `3.12` as text, not a number. Without quotes, YAML can read `3.10` as `3.1`. Quotes prevent that bug.
- `run: |` — the `|` means: the next indented lines are one multi-line command block.
- `pip install -r requirements-serving.txt` — install the same libraries as Day 15.
- `pip install pytest ruff` — install the test and lint tools. They are not in `requirements-serving.txt`, because the running API does not need them. Keep serving libraries and dev tools separate.
- `ruff check src tests` — lint step. Same command as your Mac.
- `PYTHONPATH=src pytest -q` — test step. Same command as your Mac.
- `docker build -t churn-api:ci .` — build step. It proves the Dockerfile still works. Tag `ci` means: this image is only a check. It is not a release.

Why this order? Cheap checks first.
Lint takes seconds. Tests take longer. Docker build takes longest.
Fail fast, save time. This is a real platform habit.

### Step 4 — Commit and push (~30 minutes)

```bash
git add .github/workflows/ci.yml
git commit -m "Add CI workflow: lint, test, build"
git push
```

Commit any other files CI needs: `src/`, `tests/`, `data/churn.csv`, `requirements-serving.txt`, `Dockerfile`, and `.dockerignore`. The tests read `data/churn.csv`, so CI fails without it. The model file is ignored by `.gitignore`, so add it by force: `git add -f models/model.joblib`.

### Step 5 — Watch CI run (~30 minutes)

Open your repository on GitHub. Click the **Actions** tab.
You should see the `CI` workflow running, then finishing.
Green check means all steps passed.
Red X means a step failed. Click the run, click the failed step, read the log.
The log shows the same error you would see on your Mac.

Expected output shape in the test step log: a line like `5 passed`.
In the build step log: Docker build lines ending with a success message.

### Step 6 — Break it on purpose, then fix it (~45 minutes)

This step teaches you to trust CI.
Make a small, safe break: add an unused import to a file in `src/`.
Example: add `import json` to a file that does not use `json`.
Commit and push. Watch CI fail at the Lint step.
Then remove the line, commit, push. Watch CI go green again.

You now know: CI really checks. It is not decoration.

Write 5 lines in `notes/day17.md`: what CI is, workflow vs job vs step, why lint runs first, and what the amd64 runner means for your image.

## 4. Check yourself

- `.github/workflows/ci.yml` exists in the repository root.
- A push starts the `CI` workflow in the Actions tab.
- The workflow has lint, test, and Docker build steps, in that order.
- A deliberate lint error makes CI fail. Removing it makes CI pass.
- `ruff check src tests` and `PYTHONPATH=src pytest -q` pass on your Mac with the same commands.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

The Day 15–17 checks should pass.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If the workflow does not appear in the Actions tab, check the path. It must be `.github/workflows/ci.yml` in the repository root. A common mistake is putting `.github` inside a subfolder.

If GitHub reports a YAML error, check indentation. Use spaces, never tabs. Each level is 2 more spaces. Also check that `python-version` has quotes: `"3.12"`.

If the test step fails with `ModuleNotFoundError: No module named 'churn_platform'`, the `PYTHONPATH=src` part is missing from the test command.

If the build step fails at `COPY models`, the model file is not committed. Check with `git ls-files models/`. In this course, commit the small model file.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"Every push runs CI on GitHub Actions: Ruff lint first, then pytest, then a Docker build, so broken code is caught before merge."

## Done when

- [ ] `ruff check src tests` passes locally
- [ ] `PYTHONPATH=src pytest -q` passes locally
- [ ] `.github/workflows/ci.yml` is pushed and runs on push and pull request
- [ ] CI shows green for good code and red for a deliberate lint error
- [ ] You can explain workflow, job, step, trigger, and runner in simple words
- [ ] `notes/day17.md` is written
