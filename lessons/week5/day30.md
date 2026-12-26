# Day 30 — Resume, Interview Drills, Application Plan

**Time:** ~6 hours · **You need:** Day 29 (polished portfolio), your notes from all 30 days.

## 1. The idea

Today you turn 30 days of work into a job search. Three products: a resume tailored to MLOps/platform roles, practiced interview answers, and a written application plan.

Your position, stated honestly: senior software engineer, some DevOps experience, new to ML, with a complete MLOps platform project. Your target: MLOps / ML Platform roles that lean DevOps and platform, not ML modeling roles. This is a strong position. Platform teams need engineers who understand both software delivery and ML systems. That is exactly what you built.

New words, defined simply:

- **Resume** (also called CV): a 1–2 page document listing your experience and skills.
- **Tailored:** adjusted for one type of job. A tailored resume puts the most relevant skills first.
- **Bullet point:** one short line in a resume, usually starting with a strong verb: "Built…", "Automated…", "Reduced…".
- **System design interview:** you design a system out loud on a whiteboard or shared screen. The interviewer checks how you think, not only the final answer.
- **Drill:** a practice exercise you repeat until it feels easy.

Rules for the resume:

1. No invented experience. Your project is a project — label it as one. Your software and DevOps experience is real — lead with it.
2. Numbers only when real: dataset size, model metric, pipeline steps, test count.
3. Keywords from real job posts: MLOps, ML platform, CI/CD, Docker, Kubernetes, Terraform, MLflow, model registry, drift monitoring, FastAPI, GitHub Actions. Only list tools you actually used or studied in this course, and be ready to talk about each one.
4. One page if possible, two pages maximum.

## 2. Worked example

Weak bullet vs. strong bullet. Same work, different writing:

Weak: "Worked on a machine learning project with Docker and MLflow."

Strong: "Built a churn prediction platform: scheduled training pipeline with data validation, MLflow model registry with promotion guardrails, FastAPI serving in Docker, GitHub Actions CI/CD, PSI drift monitoring with alert thresholds."

Why the strong one works: it names the system, lists the platform pieces, and uses the keywords hiring teams search for. Every part is true and comes from this course.

A worked interview answer, in simple structure — problem, design, guardrails, cost:

**Question:** "How would you deploy a new model version safely?"

**Answer shape:** "First, the new model is a challenger. It must beat the current production model on the same test data by a clear margin. Then I use shadow deployment to compare predictions on real traffic without affecting users. Then a canary release to a small share of traffic while I watch error rates and latency. **Latency** is how long a request takes. If metrics get worse, I roll back to the previous registry version in one step — and I practice that rollback before I need it."

Notice: every sentence uses a concept from this course. You do not need new knowledge. You need your knowledge, organized.

## 3. Your turn

**Step 1.** Collect 5 real job posts for MLOps / ML Platform roles. Copy the required skills from each into `project/notes/day30-job-posts.md`. Mark which skills you have from this course and your past work, and which are gaps. Gaps are normal. Write how you would close the top 2 gaps.

**Step 2.** Write your resume. Structure:

1. Name, contact, GitHub link.
2. Summary: 2–3 lines. Senior software engineer, DevOps experience, MLOps platform project, target role.
3. Skills: grouped — Languages (Python), ML platform (MLflow, model registry, drift monitoring), DevOps (Docker, Kubernetes, Terraform, GitHub Actions, CI/CD), Serving (FastAPI, REST).
4. Project: the churn platform, 4–6 strong bullets, with a link to the repository.
5. Work experience: your real roles, bullets rewritten to highlight platform, automation, and reliability work.
6. Education and courses: brief.

Save it as `project/notes/resume.md` first. Make the final PDF or document version after the text is right.

Run after this step: read the resume as a hiring manager with 30 seconds. Can they see "MLOps platform engineer" immediately? If not, move the project and skills higher.

**Step 3.** Interview drills. Write answers in `project/notes/day30-interview.md`, each 5–8 short sentences, using your project as the example:

1. **System design:** "Design an ML platform for a team with 5 models." Cover: data, training pipeline, registry, serving, monitoring, CI/CD. Draw it like your Day 29 diagram.
2. **CI/CD for ML:** "How is CI/CD for ML different from normal software?" Cover: code tests plus data validation, model evaluation gates, registry promotion, rollback.
3. **Drift:** "How do you know a production model is becoming bad?" Cover: data drift vs. concept drift, PSI, thresholds, alert, retraining trigger.
4. **Serving:** "How do you serve a model to many users?" Cover: container, replicas, Service, probes, latency, cost per hour, canary.
5. **Failure story:** "Tell me about a failure in your project and what you changed." Use a real moment from the course: a broken pipeline, a wrong label, a worse model blocked by the guardrail.

Practice each answer out loud once. Speaking is a different skill from writing.

**Step 4.** Application plan. In `project/notes/day30-plan.md`, write:

- Target roles and company types (platform-leaning MLOps first).
- A weekly target you can really do, for example 5 tailored applications per week. Quality over quantity: tailor the summary and project bullets to each post.
- Where you will apply, and how you will track applications (a simple table: company, role, date, status).
- A weekly rhythm: applications, one interview drill session, one small project improvement. Small and steady beats a short burst.
- A review date in 2 weeks: what replies came, what to change.

**Step 5.** Final checkpoint. Open `CHECKPOINTS.md` in the course root and read the final (Day 30) checkpoint section. Prepare exactly what it asks for.

## 4. Check yourself

- 5 job posts reviewed, skills and gaps written down.
- Resume exists, tailored to MLOps/platform roles, no invented experience, real numbers only.
- 5 interview answers written and practiced out loud once.
- Application plan written with a weekly target and a tracking table.
- Final checkpoint in `CHECKPOINTS.md` read and prepared.
- From the `project/` folder, run: `python checks/run_checks.py --week 4` one last time to confirm the project is still green. **Green** means all checks pass.

## 5. Hint

<details>
<summary>Hint: a job post asks for a tool you have not used</summary>

Do not invent experience. Map it to what you know: "I have not used Airflow in production. I built the pipeline with task functions and cron, and I know Airflow adds a scheduler, a database, and a UI. On a team with many pipelines I would choose Airflow or Prefect." This answer shows judgment, which is what platform interviews test.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"I am a senior software engineer moving into MLOps platform work, and I built a complete churn platform — pipeline, registry, serving, CI/CD, drift monitoring, and safe promotion — to prove it."

## Done when

- [ ] Resume tailored to MLOps/platform roles, honest and specific.
- [ ] 5 interview answers written and spoken once.
- [ ] Application plan with weekly target and tracking table.
- [ ] Final checkpoint prepared.
- [ ] I can explain my whole platform in 2 minutes, in simple words.
