# Day 29 — Portfolio Polish: README, Diagram, Demo Script

**Time:** ~6 hours · **You need:** The full project from Weeks 1–4. This is a writing and cleanup day. No new concepts.

## 1. The idea

You built a churn prediction platform: data pipeline, training, MLflow registry, FastAPI service, Docker, GitHub Actions, Kubernetes manifests, Terraform example, drift checks, retraining guardrails.

Now other people must understand it fast. A hiring manager may spend 2 minutes on your repository. The README is the front door. If the README is clear, they look deeper. If it is empty or confusing, they close the tab.

New words, defined simply:

- **Portfolio:** the collection of work you show to prove your skills. This project is the center of yours.
- **README:** the first document in a repository. It explains what the project is, how to run it, and what decisions you made.
- **Architecture diagram:** a picture of the parts of a system and how they connect.
- **Mermaid:** a way to write diagrams as text. GitHub turns the text into a picture automatically. Text diagrams are easy to update and review in Git.
- **Trade-off:** a choice where you gain one thing and lose another. Example: "I chose cron over Airflow: simpler and lighter, but fewer features." Interviewers love trade-offs because real engineering is trade-offs.
- **Demo script:** a short, practiced plan for showing the project live: what you run, what you say, in what order.

DevOps analogy: a good README is like a good runbook. A **runbook** is the document that tells the next engineer how to run and fix a system. Write for a tired engineer at 02:00 — short sentences, exact commands.

Rules for today:

1. Every command in the README must work. Test each one.
2. No invented numbers. If you write an accuracy, it must come from your real MLflow runs.
3. Honest limits. Say what is local, what is optional, what you would do next. Honesty reads as senior.
4. Simple English. Short sentences. The same style as these lessons.

## 2. Worked example

A small README section for an invented project. Study the shape, then write yours.

````markdown
## What this is

A house-price prediction service. It trains a model, registers it in
MLflow, and serves predictions from a FastAPI container.

## Architecture

```mermaid
flowchart LR
    DATA[Data] --> TRAIN[Training pipeline]
    TRAIN --> REG[MLflow registry]
    REG --> API[FastAPI service]
    API --> USER[User]
    DATA --> DRIFT[Drift check - PSI]
```

## Run it

```bash
docker build -t house-api .
docker run -p 8000:8000 house-api
curl http://localhost:8000/health
```

## Decisions and trade-offs

- Cron instead of Airflow: the pipeline is small, and my laptop has
  8 GB of RAM. Airflow would be the choice for many pipelines.
- One Kubernetes replica locally: enough to prove the manifests work.
````

Note the shape: what it is, a diagram, exact run commands, decisions with reasons. The mermaid block uses `flowchart LR` (left to right). Each `A[Label]` is a box. Each `-->` is an arrow. That is all the mermaid you need today.

A demo script example, 3 minutes:

1. (30s) "This is a churn platform. Data flows here, training here, serving here." Point at the diagram.
2. (60s) Run the pipeline. Show tasks in order. Show the promotion decision in the log.
3. (60s) Start the API. Send one prediction request. Show the response.
4. (30s) Show the drift check output. "If PSI passes 0.25, we retrain, but promotion still needs to beat the champion."

## 3. Your turn

**Step 1.** Clean the repository. Remove dead files and TODO stubs that are no longer true. Make sure folder names match what the README will say. Run your tests one more time. From `project/`, also run: `python checks/run_checks.py --week 4`

**Step 2.** Write `project/README.md` with these sections, in this order:

1. **Title + 2-sentence summary.** What it is, who it is for.
2. **Architecture** — a mermaid diagram of your real system: data, pipeline tasks, MLflow registry, FastAPI, Docker, GitHub Actions, drift check. Only boxes that exist.
3. **Run it** — exact commands: install, train, run API, one prediction request with `curl`, run drift check. Test every command on your laptop as you write it.
4. **How it works** — short paragraphs: training pipeline, promotion guardrail, drift monitoring, deployment (Docker + optional Kubernetes), infrastructure (Terraform example + cloud mapping).
5. **Decisions and trade-offs** — at least 4, each with a reason. Use your notes: cron/Prefect vs. Airflow, 1 replica locally, SageMaker mapping with endpoint cost warning, PSI thresholds, margin for promotion.
6. **Results** — real numbers from your MLflow runs: model type, accuracy or other metric, dataset size. No invented numbers.
7. **Limits and next steps** — honest list: local only, small data, what you would add in a real team (remote state, shadow deployment, real cloud deploy).
8. **Project structure** — a short tree of the main folders with one line each.

Run after this step: read the README top to bottom as if you are a stranger. Fix anything that needs knowledge only you have.

**Step 3.** Write `project/notes/demo-script.md`. A 3–5 minute script: what you show, what you run, what you say. Include a backup plan: screenshots or saved outputs in case live commands fail. Practice it once out loud, with a timer.

**Step 4.** Final check of the repository as a stranger: clone or copy the project to a new folder, follow only the README, and confirm you can run the API and one prediction. Fix the README where you got stuck. This step finds the missing steps everyone forgets.

## 4. Check yourself

- README has all 8 sections. Every command was tested.
- The mermaid diagram matches the real system. No invented boxes.
- Results numbers match your MLflow runs.
- Trade-offs each have a reason. Limits are honest.
- Demo script exists and you practiced it once with a timer.
- A fresh copy of the project runs by following only the README.

## 5. Hint

<details>
<summary>Hint: the README is becoming very long</summary>

Move detail into `notes/` and link to it. The README keeps: summary, diagram, run commands, decisions, results, limits. A reader who wants depth clicks the link. A reader with 2 minutes still gets the full story.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"My portfolio project is a complete churn platform — pipeline, registry, serving, CI/CD, drift monitoring, and guardrails — documented so another engineer can run it from the README alone."

## Done when

- [ ] README has summary, diagram, run commands, decisions, results, limits, structure.
- [ ] Every README command was tested, including from a fresh copy.
- [ ] Numbers in the README are real.
- [ ] Demo script written and practiced once.
- [ ] Repository is clean: no dead files, no false TODOs.
