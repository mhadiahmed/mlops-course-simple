# Day 28 — Security and Cost Basics, Week 4 Review

**Time:** ~6 hours · **You need:** Week 3 (Docker, GitHub Actions), Days 22–27.

## 1. The idea

A working ML platform is not enough. It must also be safe and not waste money. Today covers the basics that every MLOps/platform job expects. No new tools to install. You review your own project with a security and cost checklist.

New words, defined simply:

- **Secret:** a value that must stay private. Passwords, API keys, access tokens. A **token** is a secret string that proves identity, like a password for programs.
- **Least privilege:** give each person and each program only the permissions it needs, and no more. Your CI may push a Docker image. It does not need permission to delete the database.
- **Image scanning:** a tool checks your Docker image for known security problems in its libraries. A known problem is called a **vulnerability**. Scanning tells you which library to update.
- **Idle resource:** a cloud resource that runs but does no useful work. An idle endpoint from Day 24 still costs money every hour.
- **Environment variable:** a named value given to a program when it starts, like `API_KEY=...`. Secrets are passed this way, not written in code.
- **`.gitignore`:** the file that tells Git which files to never commit. Secrets and state files belong there.

DevOps analogy: you already know this from software work. ML adds two things: model files and data files also need protection, and GPU or endpoint resources make idle cost much larger.

The rules, in simple form:

1. Secrets never go in code, never in Git, never in Docker images. They come from environment variables or a secrets manager. A **secrets manager** is a service that stores secrets and gives them only to approved programs.
2. If a secret was ever committed to Git, treat it as public. Change it (this is called **rotating** the secret). Deleting the line is not enough, because Git history keeps it.
3. Least privilege everywhere: CI tokens, cloud users, Kubernetes service accounts. A **service account** is an identity for a program, not a person.
4. Scan images in CI. Fail or warn on serious vulnerabilities. Update base images regularly. A **base image** is the starting image in your `Dockerfile`, like `python:3.12-slim`.
5. Delete idle resources. Tag everything. Set billing alerts. Review the bill.
6. Protect data: customer data in training files is still customer data. Do not commit real customer data to Git. Your churn CSV is a public practice dataset, which is fine — say so in your README.

## 2. Worked example

A tiny review of an invented project. This is not your project. Study the shape: problem, why it matters, fix.

| # | Finding | Why it matters | Fix |
|---|---|---|---|
| 1 | API key written in `train.py` | Anyone with the code has the key | Move to environment variable, rotate the key |
| 2 | CI token can do everything in the cloud account | A stolen token controls everything | Least privilege: CI may only push images and deploy |
| 3 | Base image `python:3.9` from 2 years ago | Known vulnerabilities, no fixes | Update base image, add scanning step in CI |
| 4 | Test endpoint running for 3 weeks | Paid every hour, used by nobody | Delete it, add a billing alert, tag resources |
| 5 | `terraform.tfstate` committed to Git | State can contain secret values | Remove from Git, add to `.gitignore`, rotate exposed secrets |

One worked fix in code. Bad:

```python
API_KEY = "abc123-secret-value"
```

Good:

```python
import os

API_KEY = os.environ["API_KEY"]
```

Line by line: `import os` loads Python's operating-system module. `os.environ["API_KEY"]` reads the value from the environment when the program starts. If the variable is missing, the program fails immediately with a clear error. Failing early is good: better than running with a wrong or empty key.

In GitHub Actions, you store the secret in the repository settings and pass it to a step as an environment variable. The secret value never appears in your workflow file.

## 3. Your turn

**Step 1.** Secret search. In `project/`, search your code and config for risky words:

```bash
grep -RInE "password|secret|api_key|token" --exclude-dir=.git .
```

Read every match. A variable name is fine. A real secret value is not. Fix any real value: move it to an environment variable and rotate it. Write what you found in `project/notes/day28.md`. "Found nothing" is also a result — write that.

**Step 2.** Check `.gitignore`. It must cover at least: `.env`, `*.tfstate`, `.terraform/`, `__pycache__/`, and local model or data files that should not be committed. Add missing lines.

Run after this step: `git status` in `project/` and confirm no secret or state files are waiting to be committed.

**Step 3.** Least-privilege review. List every identity in your system: your GitHub Actions token, any cloud user, any Kubernetes service account. For each, write what it can do and what it actually needs. If you have no cloud account, write the plan for Day 24's AWS mapping instead: which IAM permissions CI needs (push image to ECR, deploy), and which it must not have (delete buckets, change billing).

**Step 4.** Image scanning plan. Add a note to `notes/day28.md`: which scanner you would add to CI (for example Trivy, a free image scanner), where in the pipeline it runs (after build, before push), and what happens on a serious finding (fail the build). Installing and running the scanner is optional today; the plan is required. If you do run it, record the result honestly.

**Step 5.** Cost review. List every resource in your project that could cost money in the cloud: endpoint, training jobs, storage, registry. For each: when it bills, how you stop the billing, and how you would notice if you forgot. Connect this to your Day 24 cost checklist.

**Step 6.** Week 4 review. Re-read your notes from Days 22–27. In `notes/day28.md`, write one simple sentence for each day: Kubernetes, Terraform, cloud mapping, orchestration, drift, guardrails. Then write the 3 things from this week you understand least. You will review them before Day 29.

**Step 7.** Checkpoint. Open `CHECKPOINTS.md` in the course root and read the Week 4 checkpoint section. Prepare exactly what it asks for. Do not guess — follow the file.

## 4. Check yourself

- The secret search is done and the result is written in `notes/day28.md`.
- `.gitignore` covers secrets, state, and cache files. `git status` shows nothing dangerous.
- Least-privilege, scanning, and cost reviews are written.
- Week 4 review sentences and your 3 weakest topics are written.
- You have read the Week 4 checkpoint in `CHECKPOINTS.md`.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: grep finds many matches and you are not sure which are real secrets</summary>

A match is a problem only if a real secret **value** is in the file: a long random string, a password, a key. Words like `token` in a comment or a variable name are fine. When in doubt, ask: "If this file became public today, could someone use this value to access something?" If yes, rotate it and move it to an environment variable.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"I keep secrets out of code and Git, give every identity least privilege, scan images in CI, and delete idle resources so the platform stays safe and cheap."

## Done when

- [ ] I can define secret, least privilege, image scanning, and idle resource.
- [ ] Secret search done, `.gitignore` checked.
- [ ] Least-privilege, scanning, and cost reviews written in `notes/day28.md`.
- [ ] Week 4 review done, 3 weakest topics named.
- [ ] Week 4 checkpoint read and prepared.
