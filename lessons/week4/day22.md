# Day 22 — Kubernetes Basics: Run Your API in a Cluster

**Time:** ~6 hours · **You need:** Week 3 (FastAPI app, Docker image, `/health` endpoint). Running a real cluster today is **optional**.

## 1. The idea

In Week 3, Docker ran one container on your laptop. If that container stopped, your API stopped. Nothing restarted it.

**Kubernetes** (short name: **K8s**) is a system that runs containers for you and keeps them running. You tell it what you want. It checks the real state. If the real state is different, it fixes it.

DevOps analogy: Docker is like starting one server by hand. Kubernetes is like a supervisor program that starts the server, watches it, and restarts it when it fails.

New words, defined simply:

- **Cluster:** a group of machines that Kubernetes controls. Today, if you try it, the cluster is one small fake machine inside Docker on your laptop.
- **Pod:** the smallest unit Kubernetes runs. A pod holds one container in our project. Your API container runs inside a pod.
- **Deployment:** a file that says "run this image, keep N copies running." If a pod dies, the Deployment makes a new pod.
- **Replica:** one copy of your pod. "2 replicas" means 2 copies of the API.
- **Service:** a stable network name and port for your pods. Pods die and get new addresses. The Service address does not change. Users and other programs call the Service, not the pod.
- **Manifest:** a YAML file that describes what you want. You give the manifest to Kubernetes. This is the same idea as a Docker Compose file, but for Kubernetes.
- **Probe:** a health check that Kubernetes runs again and again. A **readiness probe** asks "can this pod take traffic now?" A **liveness probe** asks "is this pod still alive, or must I restart it?" Our probes call your `/health` endpoint.
- **kubectl:** the command-line tool you use to talk to Kubernetes.
- **kind / k3d:** small tools that make a temporary Kubernetes cluster inside Docker on your laptop. kind means "Kubernetes in Docker."

**RAM warning — read this first.** Your MacBook Air M1 has 8 GB of RAM. A local cluster plus Docker plus your editor can use most of it. The laptop will become slow. This is normal. Rules for today:

1. Use **1 replica** only.
2. Close programs you do not need.
3. The cluster is **temporary**. Delete it at the end of the day. Always.
4. If the laptop becomes very slow, delete the cluster and only read the manifests. Reading and understanding the files is the main goal today. Many MLOps jobs test if you can read and write these files. They do not test your laptop.

## 2. Worked example

This example is a tiny "hello" app. It is not your churn API. Read it slowly.

File `hello.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hello
  template:
    metadata:
      labels:
        app: hello
    spec:
      containers:
        - name: hello
          image: nginx:alpine
          ports:
            - containerPort: 80
```

Line by line:

- `apiVersion: apps/v1` — which version of the Kubernetes language this file uses. A Deployment uses `apps/v1`.
- `kind: Deployment` — what type of object this is.
- `metadata.name: hello` — the name of this Deployment.
- `spec` — the state you want. "Spec" is short for specification.
- `replicas: 1` — keep 1 copy running.
- `selector.matchLabels.app: hello` — this Deployment controls pods with the label `app: hello`. A **label** is a small tag on a pod, like a name sticker.
- `template` — the plan for each pod the Deployment makes.
- `template.metadata.labels.app: hello` — each new pod gets the sticker `app: hello`. This must match the selector.
- `containers` — the list of containers in the pod. Here there is one.
- `image: nginx:alpine` — the Docker image to run.
- `containerPort: 80` — the container listens on port 80.

If you had a cluster, you would run:

```bash
kubectl apply -f hello.yaml
kubectl get pods
```

`apply` means "make the cluster match this file." Expected output shape (names and times will differ):

```text
deployment.apps/hello created
NAME                     READY   STATUS    RESTARTS   AGE
hello-7d9c8f6b5-x2abc    1/1     Running   0          20s
```

`READY 1/1` means 1 of 1 containers in the pod is ready. `Running` means the pod is working.

## 3. Your turn

Work in the `project/` folder. Your `k8s/` folder already exists.

**Step 1.** Create `project/k8s/deployment.yaml` for your churn API. Use the worked example as the shape. Change these values: name `churn-api`, label `app: churn-api`, image `churn-api:latest`, `containerPort: 8000` (your FastAPI port), `replicas: 1`. Then add two new parts under the container:

```yaml
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 15
            periodSeconds: 20
          resources:
            requests:
              memory: "128Mi"
              cpu: "100m"
            limits:
              memory: "256Mi"
              cpu: "500m"
```

What this means: Kubernetes waits 5 seconds, then calls `/health` every 10 seconds for readiness. If readiness fails, the pod gets no traffic. If liveness fails many times, Kubernetes restarts the pod. `requests` is the minimum memory and CPU the pod needs. `limits` is the maximum it may use. Small limits protect your 8 GB laptop.

Run after this step: open the file and read it top to bottom. Check that every label says `churn-api`.

**Step 2.** Create `project/k8s/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: churn-api
spec:
  type: ClusterIP
  selector:
    app: churn-api
  ports:
    - port: 80
      targetPort: 8000
```

What this means: other programs inside the cluster call `churn-api` on port 80. The Service sends the traffic to pods with label `app: churn-api`, on port 8000. `ClusterIP` means the Service is only reachable inside the cluster. That is the safe default.

Run after this step: check that `selector.app` in the Service matches the pod label in the Deployment. If they do not match, the Service finds no pods. This is the most common beginner error.

**Step 3 (optional, only if your laptop has free RAM).** Try a temporary cluster with kind:

```bash
kind create cluster --name churn
kind load docker-image churn-api:latest --name churn
kubectl apply -f k8s/
kubectl get pods
kubectl get services
kubectl port-forward service/churn-api 8000:80
```

`kind load docker-image` copies your local image into the cluster, because the cluster cannot see your laptop's Docker images. `port-forward` connects your laptop port 8000 to the Service, so you can test with `curl http://localhost:8000/health` in a second terminal.

**Step 4 (required if you did Step 3).** Delete the cluster:

```bash
kind delete cluster --name churn
```

Run after this step: `docker ps` should show no kind containers. Your RAM is free again.

**Step 5.** In `project/notes/day22.md`, write 5 short lines: what a pod is, what a Deployment does, what a Service does, what each probe does, and why you used 1 replica.

## 4. Check yourself

- `k8s/deployment.yaml` and `k8s/service.yaml` exist. Labels match in both files.
- If you ran the cluster: `kubectl get pods` showed `1/1 Running`, and `/health` answered through port-forward. Then you deleted the cluster.
- If you did not run the cluster: that is fine. You can still explain every line.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: pod is not Running, or Service finds no pods</summary>

Run `kubectl describe pod <pod-name>` and read the Events at the bottom. `ImagePullBackOff` usually means the cluster cannot find the image — did you run `kind load docker-image`? If the Service has no endpoints, compare the Service `selector` with the pod `labels`. They must be identical.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"Kubernetes keeps my API container running: a Deployment maintains the replicas, probes check health, and a Service gives the pods one stable address."

## Done when

- [ ] I can define pod, Deployment, Service, replica, and probe in simple words.
- [ ] `k8s/deployment.yaml` has 1 replica, both probes, and small resource limits.
- [ ] `k8s/service.yaml` selector matches the pod label.
- [ ] If I created a cluster, I deleted it.
- [ ] `notes/day22.md` is written.
