# poc_kubernetes_scanner

A foundation for running a read-only Kubernetes misconfiguration scanner as an CronJob.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -U pip uv
python -m uv pip install -e .
```

## Local checks

```powershell
uv run ruff format .
uv run ruff check .
```

## Add a scanner

Implement a class with `name` and `scan(state)`, then register it in `SCANNERS`.

## Docker

```powershell
docker build -t kubernetes-scanner:latest .
docker run --rm kubernetes-scanner:latest
```

## Deploy the misconfigured app

Apply the manifest, which creates the `app-cluster` namespace and `misconfigured-app` Deployment:

```powershell
kubectl apply -f k8s\misconfigured-app.yaml

# Delete
kubectl delete -f k8s\misconfigured-app.yaml
```

## Deploy the scanner

Apply the manifest, which creates the `compliance-cluster` namespace and `kubernetes-scanner` Deployment:

```powershell
minikube image build -t kubernetes-scanner:latest .
kubectl apply -f k8s\kubernetes-scanner.yaml

# Delete
kubectl delete -f k8s\kubernetes-scanner.yaml
```
