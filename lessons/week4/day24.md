# Day 24 — One Cloud ML Platform: AWS SageMaker, Mapped to Your Stack

**Time:** ~6 hours · **You need:** Weeks 1–3 (training, MLflow, FastAPI, Docker, GitHub Actions), Day 23 (Terraform).

## 1. The idea

You built a full ML platform on your laptop: training code, MLflow for tracking and the model registry, a FastAPI service in Docker, and GitHub Actions for CI/CD.

Cloud companies sell the same pieces as managed services. **Managed** means the cloud company runs the machines. You use the service. You pay for what you use.

Today you learn **one** cloud path well: **Amazon SageMaker**, the ML platform on AWS (Amazon Web Services). You only learn the concepts and how they map to your local stack. You do not need to create anything. You do not need to spend money.

The other two big clouds have the same ideas with different names: **Vertex AI** on Google Cloud, and **Azure Machine Learning** on Microsoft Azure. Learn one deeply. In interviews, say the names of the others and explain that the concepts map across.

New words, defined simply:

- **S3:** AWS storage for files. Model files and data files live in S3 **buckets**. A bucket is a named container for files. This matches your fake `model_bucket` from Day 23.
- **ECR:** AWS storage for Docker images. Your CI pushes the API image to ECR. This is like Docker Hub, but private inside AWS.
- **SageMaker Training Job:** AWS runs your training code on a machine it manages, then stops the machine. You pay only while it runs.
- **SageMaker Model Registry:** a list of model versions with approval status. This matches your MLflow registry.
- **SageMaker Endpoint:** your model running as an HTTP service that AWS manages. This matches your FastAPI container. **An endpoint runs all day and you pay for every hour it runs.** This is the most common surprise bill.
- **SageMaker Pipelines:** steps for training and evaluation, run in order. This matches the pipeline you will build on Day 25.
- **SageMaker Model Monitor:** checks live data for drift. This matches the drift code you will write on Day 26.
- **IAM:** AWS permissions. IAM decides who and what may do each action. Day 28 covers this more.

DevOps analogy: you already run these pieces yourself with Docker, MLflow, and GitHub Actions. SageMaker is the same architecture, but AWS operates the machines and you pay per hour of use.

**Cost warnings — read carefully:**

1. A SageMaker Endpoint costs money every hour until you delete it. Forgetting one endpoint for a month is a real and common bill.
2. Training jobs stop by themselves. Endpoints do not.
3. "Free tier" means a small free amount for some services, for a limited time, with conditions. It is not "free forever" and it does not cover everything. Read the conditions before you create anything.
4. If you ever use a cloud account: set a **billing alert** first (an email when cost passes a small limit), create resources only for a short test, and delete them the same day. `terraform destroy` from Day 23 is one way to delete everything at once.
5. Today requires **no cloud account and no paid resources**. The mapping table is the deliverable.

## 2. Worked example

Here is a worked mapping for a different, tiny project: a house-price model. Study the shape. Your exercise uses the same shape for churn.

| Piece | Local stack | AWS equivalent | Notes |
|---|---|---|---|
| Training code | `train.py` on laptop | SageMaker Training Job | Machine stops after training |
| Experiment tracking | MLflow runs | SageMaker Experiments / MLflow on AWS | Same idea: record params and metrics |
| Model versions | MLflow registry | SageMaker Model Registry | Approval before deploy |
| Model files | `models/` folder | S3 bucket | Versioned files |
| API image | Docker image on laptop | Image in ECR | CI pushes the image |
| Serving | FastAPI container | SageMaker Endpoint | **Paid per hour while it runs** |
| CI/CD | GitHub Actions | GitHub Actions + AWS deploy step | Same pipeline, new last step |
| Drift checks | `drift.py` | SageMaker Model Monitor | Scheduled checks |

Read the table row by row. Each local piece has one cloud equivalent. Nothing in your architecture changes. Only the operator changes: you, or AWS.

One worked decision, in simple words: "For a small team with low traffic, I keep serving on a small container service instead of a SageMaker Endpoint, because the endpoint charges for every hour, even at night with no requests. I use SageMaker for training jobs, because those machines stop when training ends."

That is the kind of sentence interviewers want: a choice, plus the reason, plus the cost.

## 3. Your turn

**Step 1.** Create `project/notes/day24-cloud-mapping.md`. Copy the table shape from the worked example. Fill it in for your churn platform. Use your real file names and tools from Weeks 1–3.

Run after this step: read the table. Every row must name a real part of your project.

**Step 2.** Under the table, write a short section: "What I would move to AWS first, and why." Pick one piece. Give a cost reason and a reliability reason. Reliability means: how often it works without failing.

**Step 3.** Write a section: "What I would keep local or self-managed, and why." Pick one piece. Example reasons: cost at low traffic, simple needs, or learning value.

**Step 4.** Write a "Cost safety checklist" section with at least 5 items. Include: billing alert, delete endpoints after tests, tag resources with the project name, use `terraform destroy`, and check the bill weekly. A **tag** is a label on a cloud resource, like the Kubernetes labels from Day 22. Tags help you find and delete your resources.

**Step 5.** Add one line naming the equivalents on the other clouds: Vertex AI (Google Cloud) and Azure Machine Learning (Microsoft). One line only. Today is about depth on one platform.

**Step 6.** Look at your Day 23 `terraform/main.tf` comment. Update it so `model_bucket` names S3 and `api_service` names the serving choice from your mapping. Do not add real cloud resources. Do not run apply with cloud resources.

## 4. Check yourself

- `notes/day24-cloud-mapping.md` has a full mapping table for the churn platform.
- You can point at each row and say: local piece, AWS piece, one cost or operations note.
- The cost safety checklist has 5 or more items.
- You created no cloud resources and spent no money.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: you are not sure which AWS service matches a local piece</summary>

Ask: what does this piece do? Store files → S3. Store images → ECR. Run training → Training Job. List model versions → Model Registry. Answer HTTP requests → Endpoint. Run steps in order → Pipelines. Watch live data → Model Monitor.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"My local stack maps directly to SageMaker: training jobs for training, the model registry for versions, S3 and ECR for storage, and endpoints for serving — and endpoints must be deleted because they bill by the hour."

## Done when

- [ ] I can map every part of my churn platform to an AWS service.
- [ ] I know which parts bill by the hour and which stop by themselves.
- [ ] My mapping file has a move-first choice, a keep-local choice, and a cost checklist.
- [ ] I can name Vertex AI and Azure Machine Learning as the equivalents.
- [ ] I spent no money today.
