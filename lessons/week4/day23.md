# Day 23 — Terraform Basics: Infrastructure as Code

**Time:** ~6 hours · **You need:** Day 22 (manifests: you describe what you want in a file).

## 1. The idea

Yesterday you wrote a YAML file. Kubernetes read the file and made the cluster match it. Terraform does the same thing, but for cloud resources: storage buckets, servers, databases, networks.

New words, defined simply:

- **Infrastructure:** the machines and services your app needs. Servers, storage, networks.
- **IaC:** short for **Infrastructure as Code**. You describe infrastructure in files. A tool reads the files and creates the infrastructure. The files go in Git, like normal code. Your team can review changes before they happen.
- **Terraform:** a popular IaC tool. You write files that end in `.tf`.
- **Resource:** one thing Terraform manages. One bucket is a resource. One server is a resource.
- **Provider:** a plugin that teaches Terraform how to talk to one cloud. The AWS provider talks to AWS. The Google provider talks to Google Cloud.
- **State:** Terraform's memory. A file (usually `terraform.tfstate`) that records what Terraform created and the real IDs of those things. Terraform compares three things: your `.tf` files (what you want), the state file (what it made before), and the real cloud.
- **Plan:** a preview. `terraform plan` shows what will change. It changes nothing. Always read the plan first.
- **Apply:** `terraform apply` makes the changes in the plan real.
- **Destroy:** `terraform destroy` deletes everything Terraform made. This stops cloud costs.

DevOps analogy: a manifest is to Kubernetes what a `.tf` file is to Terraform. Both say "this is the state I want." Both tools compare want vs. real and fix the difference.

**Cost rule for today:** you will not create cloud resources. You will use a small local example that costs nothing. The local example uses a built-in resource type, so it needs no cloud account and no provider download. The ideas are the same as real cloud Terraform.

**State safety rules** (important in every job):

1. Never edit the state file by hand. Terraform trusts it. A wrong state file makes wrong plans.
2. Never commit secrets into `.tf` files or state. State files can contain secret values in plain text.
3. In a team, state lives in shared remote storage with a **lock**. A lock means only one person can apply at a time. Two applies at the same time can corrupt state.
4. Always run `plan` and read it before `apply`. If the plan says "destroy," stop and think.

## 2. Worked example

This example manages no cloud. It only records a name. It shows the full plan/apply cycle safely.

File `main.tf`:

```hcl
variable "environment" {
  type    = string
  default = "dev"
}

resource "terraform_data" "hello" {
  input = "hello-${var.environment}"
}

output "message" {
  value = terraform_data.hello.output
}
```

Line by line:

- `variable "environment"` — an input value. Other code can set it.
- `type = string` — the value must be text.
- `default = "dev"` — if nobody sets it, use `"dev"`.
- `resource "terraform_data" "hello"` — one resource. `terraform_data` is the type. `hello` is its name in this file.
- `input = "hello-${var.environment}"` — the value stored in the resource. `${...}` inserts the variable. The result is `hello-dev`.
- `output "message"` — a value Terraform prints after apply.
- `value = terraform_data.hello.output` — print the stored value.

Commands:

```bash
terraform init
terraform plan
terraform apply
```

- `init` prepares the folder. Run it once.
- `plan` shows the preview. Expected output shape:

```text
Terraform will perform the following actions:

  # terraform_data.hello will be created
  + resource "terraform_data" "hello" {
      + input  = "hello-dev"
      + output = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.
```

Read the last line every time: **1 to add, 0 to change, 0 to destroy.** That is the summary of your change.

- `apply` asks "Do you want to perform these actions?" Type `yes`. Expected output shape:

```text
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.

Outputs:

message = "hello-dev"
```

Now a `terraform.tfstate` file exists. Open it and look. Do not edit it. It records the resource and its value. This is Terraform's memory.

Finally, clean up:

```bash
terraform destroy
```

Type `yes`. Expected: `Destroy complete! Resources: 1 destroyed.`

## 3. Your turn

Work in `project/terraform/`. The folder already exists.

**Step 1.** Create `project/terraform/main.tf` for your churn platform. Use the worked example as the shape, but describe your project. Use two variables (`project_name` default `"churn-platform"`, `environment` default `"dev"`) and two `terraform_data` resources: one named `model_bucket` with input `"${var.project_name}-${var.environment}-models"`, and one named `api_service` with input `"${var.project_name}-${var.environment}-api"`. Add an output for each.

Why fake resources? In a real cloud job, these would be a real storage bucket for model files and a real service for the API. Today you learn the workflow with zero cost and zero risk. Tomorrow you will map these names to real cloud services.

Run after this step: `terraform init` inside `project/terraform/`.

**Step 2.** Run `terraform plan`. Read every line. Find the summary line. It should say 2 to add, 0 to change, 0 to destroy.

**Step 3.** Run `terraform apply`, type `yes`, and check the outputs. They should show `churn-platform-dev-models` and `churn-platform-dev-api`.

**Step 4.** Change the default of `environment` from `"dev"` to `"staging"`. Run `terraform plan` again. Read the plan. Terraform wants to change the resources because the names changed. Do **not** apply. Change the default back to `"dev"`. Run `terraform plan` one more time. It should now say "No changes."

This step teaches the core idea: plan compares files vs. state. Same files, no changes.

**Step 5.** Add a comment at the top of `main.tf` that says which real cloud resources these two fake resources stand for. A comment in Terraform starts with `#`.

**Step 6.** Run `terraform destroy` and type `yes`. Then check `.gitignore` in `project/`: it must ignore `*.tfstate` and `.terraform/`. Add those lines if they are missing. State files do not go in Git for this project.

**Step 7.** In `project/notes/day23.md`, write: what IaC is, what state is, the difference between plan and apply, and the 4 state safety rules in your own words.

## 4. Check yourself

- First plan said: `Plan: 2 to add, 0 to change, 0 to destroy.`
- Apply outputs showed `churn-platform-dev-models` and `churn-platform-dev-api`.
- After you changed the default back, plan said "No changes."
- After destroy, no resources remain. `.gitignore` ignores state files.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: plan shows changes you did not expect</summary>

Compare your `.tf` files with the state. Did you change a variable default? Did you rename a resource? Renaming a resource looks like "delete the old one, create a new one" to Terraform. Read the plan summary line first, then read the details above it.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"Terraform manages infrastructure from code files: plan previews the change, apply makes it real, and the state file records what exists."

## Done when

- [ ] I can define IaC, resource, provider, state, plan, and apply.
- [ ] `terraform/main.tf` has 2 variables, 2 resources, and 2 outputs.
- [ ] I ran plan, apply, plan again, and destroy. I spent no money.
- [ ] State files are in `.gitignore`.
- [ ] `notes/day23.md` is written.
