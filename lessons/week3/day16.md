# Day 16 — Package the API with Docker

**Time:** ~6 hours · **You need:** Day 15 (working FastAPI app). Some Docker knowledge from DevOps helps, but every word is defined here.

## 1. The idea

Your API works on your Mac.
But will it work on another computer?
That computer may have a different Python version.
It may miss a library.
Docker solves this problem.

New words first.

- **Container**: a small, isolated box that runs one program. The box has its own files and libraries. It does not change your Mac. DevOps analogy: a container is like a sealed lunch box. The food inside is the same everywhere.
- **Image**: the recipe and ingredients for a container, saved as one file-like package. You build an image once. You can start many containers from one image. Analogy: the image is the cake recipe plus ingredients. The container is one baked cake.
- **Dockerfile**: a text file with steps to build an image. Example steps: start from Python, install libraries, copy code.
- **Docker**: the tool that builds images and runs containers.
- **Colima**: a small program that runs Docker on a Mac. Docker needs a Linux system under it. Colima provides that Linux system. Colima is lighter than Docker Desktop. Lighter means it uses less RAM. On your 8GB Mac, this matters.
- **Tag**: a name and version for an image. Example: `churn-api:0.1`. The part after `:` is the version.
- **Port mapping**: connecting a port on your Mac to a port inside the container. `-p 8000:8000` means: Mac port 8000 goes to container port 8000.

One more word: **arm64**.
Your M1 chip uses the arm64 instruction set.
Most cloud servers use a different set, called amd64 (also called x86_64).
An image built on your M1 is an arm64 image by default.
It runs fast on your Mac.
It may not run on an amd64 server.
You can build for amd64 with `--platform linux/amd64`, but that build is slow on an M1.
Today you build for your own Mac only. Remember the difference for interviews.

RAM warning: Colima plus a container plus your editor is a lot for 8GB.
Rules for today:

- Start Colima with small limits: 2 CPUs, 3GB memory.
- Run one container at a time.
- Stop the container and Colima when you finish. This frees the RAM.

## 2. Worked example

This tiny example packages a hello program. It has no model.
Your exercise later will package the real churn API.

```dockerfile
# Dockerfile.hello
FROM python:3.12-slim
WORKDIR /app
COPY hello.py .
CMD ["python", "hello.py"]
```

Line by line:

- `FROM python:3.12-slim` — start from an official small Python image. `slim` means a smaller version with fewer extra tools. Smaller image, less disk, faster download.
- `WORKDIR /app` — work inside the `/app` folder in the container.
- `COPY hello.py .` — copy `hello.py` from your Mac into `/app`.
- `CMD ["python", "hello.py"]` — the command that runs when the container starts.

First create the two files, then build and run:

```bash
echo 'print("hello")' > hello.py
cat > Dockerfile.hello <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY hello.py .
CMD ["python", "hello.py"]
EOF
docker build -f Dockerfile.hello -t hello:0.1 .
docker run --rm hello:0.1
```

- `docker build` reads the Dockerfile and makes an image.
- `-t hello:0.1` gives the image the tag `hello:0.1`.
- The last `.` means: use the current folder as the build context. The **build context** is the set of files Docker can copy.
- `docker run` starts a container from the image.
- `--rm` deletes the container when it stops. This keeps your disk clean.

Expected output shape: whatever `hello.py` prints, then the container stops by itself.

Notice the order in the Dockerfile.
Things that change rarely come first.
Things that change often come last.
Docker caches each step. A **cache** is saved work from before.
If a step did not change, Docker reuses the cache. The build is faster.
That is why we copy `requirements-serving.txt` and install libraries before we copy our code.
Code changes often. Libraries change rarely.

## 3. Your turn

Work inside `project/` for all steps.
Run each step. Check the output. Then go to the next step.

### Step 1 — Install Colima and the Docker command (~45 minutes)

If you already have Docker working, skip to Step 2.
Otherwise install Colima and the Docker command-line tool with Homebrew.
Homebrew is the package manager for Mac. You used it in Week 1.

```bash
brew install colima docker docker-buildx
mkdir -p ~/.docker/cli-plugins
ln -sfn $(brew --prefix)/opt/docker-buildx/bin/docker-buildx ~/.docker/cli-plugins/docker-buildx
```

Run after this step:

```bash
colima version
docker --version
```

Expected output shape: a version number from each command.

### Step 2 — Start Colima with small limits (~15 minutes)

```bash
colima start --cpu 2 --memory 3 --disk 20
```

- `--cpu 2` gives the Linux system 2 CPUs.
- `--memory 3` gives it 3GB of RAM. Not more. Your Mac keeps the rest.

The first start downloads a small Linux image. It can take some minutes.
Later starts are faster.

Run after this step:

```bash
docker ps
```

Expected output shape: a header line and no containers. Docker is working.

RAM check: Colima now uses up to 3GB.
Close heavy programs you do not need.

### Step 3 — Write .dockerignore (~15 minutes)

Create `project/.dockerignore`:

```text
.venv
__pycache__
.git
data
notes
tests
```

This file lists things Docker must not copy into the image.
Your API does not need the training data, notes, or tests.
A smaller build context means a faster build and a smaller image.

Wait. Why not `models` in this list?
Because the API needs the model file inside the container.
The model goes in. The training data stays out.

### Step 4 — Write the Dockerfile (~60 minutes)

Create `project/Dockerfile`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements-serving.txt .
RUN pip install --no-cache-dir -r requirements-serving.txt

COPY src ./src
COPY models ./models

ENV PYTHONPATH=/app/src
ENV MODEL_PATH=/app/models/model.joblib
ENV MODEL_VERSION=0.1

EXPOSE 8000

CMD ["uvicorn", "churn_platform.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Line by line:

- `FROM python:3.12-slim` — small Python base image.
- `WORKDIR /app` — work in `/app` inside the container.
- `COPY requirements-serving.txt .` then `RUN pip install ...` — install libraries first, for the cache. `--no-cache-dir` tells pip not to save download cache inside the image. Smaller image.
- `COPY src ./src` — copy your code.
- `COPY models ./models` — copy the model file. If your model file has a different name, change this line and `MODEL_PATH` below.
- `ENV` lines set environment variables inside the container. Same idea as Day 15: config outside code.
- `EXPOSE 8000` — document that the container listens on port 8000.
- `CMD [...]` — start Uvicorn when the container starts.
- `--host 0.0.0.0` means: listen on all network interfaces inside the container. On Day 15 you used `127.0.0.1` on your Mac. Inside a container, `127.0.0.1` would block the port mapping. Containers need `0.0.0.0`. This is a common beginner mistake. Remember it.

A note about the model in the image:
in this course, the model file is small, so we copy it into the image.
In a real team, large models are usually downloaded from the model registry when the container starts, or mounted as a volume.
You know MLflow registry from Week 2. That is where a real team would get the model.
For this week, copying is simple and correct for learning.

### Step 5 — Build the image (~45 minutes)

```bash
docker build -t churn-api:0.1 .
```

The first build downloads the Python image and installs libraries.
It can take some minutes. Later builds use the cache and are faster.

Run after this step:

```bash
docker images
```

Expected output shape: a list with `churn-api` and tag `0.1`, plus a size.
Write the size in your notes. You will compare sizes on Day 21.

### Step 6 — Run the container and test it (~45 minutes)

```bash
docker run --rm -d -p 8000:8000 --memory=1g --name churn-api churn-api:0.1
```

- `-d` means detached: run in the background, give me my terminal back.
- `-p 8000:8000` maps Mac port 8000 to container port 8000.
- `--memory=1g` limits the container to 1GB of RAM. If it tries to use more, Docker stops it. Limits protect your Mac.
- `--name churn-api` gives the container a name, so you can stop it by name.
- `--rm` deletes the container when it stops.

Wait a few seconds. Then test, exactly like Day 15:

```bash
curl http://127.0.0.1:8000/health
```

Expected output shape:

```json
{"status":"ok","model_version":"0.1"}
```

Note `model_version` is now `0.1`. It came from the `ENV` line in the Dockerfile.

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"tenure_months": 7, "monthly_charges": 60.6, "support_tickets": 2, "late_payments": 1, "usage_hours": 49.8, "contract_type": "two_year"}'
```

Expected output shape: the same JSON shape as Day 15, with a probability between 0 and 1.

Check the container logs:

```bash
docker logs churn-api
```

Expected output shape: Uvicorn startup lines and one line per request.

### Step 7 — Stop everything, free the RAM (~15 minutes)

```bash
docker stop churn-api
colima stop
```

`docker stop` stops the container. Because of `--rm`, it is also deleted.
`colima stop` stops the Linux system and frees the 3GB.

Make this a habit: build, run, test, stop.
Never leave Colima running when you do not need it.

Write 5 lines in `notes/day16.md`: image vs container, why `0.0.0.0`, why libraries install before code copy, your image size, and the arm64 note in your own words.

## 4. Check yourself

- `docker build -t churn-api:0.1 .` finishes without error.
- `docker images` shows `churn-api:0.1`.
- The container answers `/health` and `/predict` through `curl`, same shapes as Day 15.
- `docker stop churn-api` and `colima stop` both succeed. RAM is free again.

Then run the course checks from `project/`:

```bash
python checks/run_checks.py --week 3
```

The Day 15 and Day 16 checks should pass. Later-day checks may still fail. That is normal.

## 5. Hint

<details>
<summary>Click to open the hint</summary>

If `docker` commands say "Cannot connect to the Docker daemon", Colima is not running. Run `colima start --cpu 2 --memory 3 --disk 20` again.

If the build fails at `COPY models ./models`, the `models` folder or the model file is missing, or `.dockerignore` excludes it. Check with `ls models/` and read your `.dockerignore`.

If `curl` cannot connect but the container is running, check three things: port mapping `-p 8000:8000` is present, Uvicorn uses `--host 0.0.0.0` in the Dockerfile, and `docker logs churn-api` shows no startup error.

If the build is very slow, you may be building for the wrong platform. Do not add `--platform` today. Build the default arm64 image for your M1.

</details>

Full solution: [../../solutions/answers.md](../../solutions/answers.md) — look only after you try.

## 6. Say it simply

"I package the API and model into a small Docker image, run it with a memory limit, and test it through the same `/health` and `/predict` endpoints."

## Done when

- [ ] Colima starts with `--cpu 2 --memory 3` and stops cleanly
- [ ] `project/Dockerfile` and `project/.dockerignore` exist
- [ ] Image `churn-api:0.1` builds
- [ ] Container runs with `--memory=1g` and answers `/health` and `/predict`
- [ ] Container and Colima are stopped; RAM is free
- [ ] `notes/day16.md` explains image, container, `0.0.0.0`, and arm64
