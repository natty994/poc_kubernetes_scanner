# poc_kubernetes_scanner

A foundation for running a read-only Kubernetes misconfiguration scanner as an CronJob.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```powershell
python -m uv run python src/app.py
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
minikube image build -t kubernetes-scanner:latest .
# docker run --rm kubernetes-scanner:latest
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
kubectl apply -f k8s\kubernetes-scanner.yaml
kubectl create job --from=cronjob/kubernetes-scanner-cronjob -n compliance-cluster kubernetes-scanner-manual
# Delete
kubectl delete -f k8s\kubernetes-scanner.yaml
```
