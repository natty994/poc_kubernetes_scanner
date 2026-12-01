# poc_kubernetes_scanner

A proof-of-concept Kubernetes scanner that identifies deployments violating security and compliance policies within a specified namespace.

- EnvironmentSecretScanner - Detects potentially sensitive environment variables (passwords, secrets, tokens, API keys)
- ResourceOwnershipScanner - Ensures required ownership labels (like "team") are present
- PrivilegedEscalationScanner - Checks that containers don't allow privilege escalation

## Run Locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```powershell
python -m pip install uv pre-commit
python -m uv run pre-commit install
python -m uv sync --reinstall
python -m uv run python src/app.py
```

## Minikube

```powershell
minikube image build -t kubernetes-scanner:latest .
```

## Docker

```powershell
docker build -t kubernetes-scanner:latest .
docker run --rm kubernetes-scanner:latest
```

## Deploy Cluster

Apply the manifest, which creates the `apps` namespace and `misconfigured-app` Deployment:

```powershell
kubectl apply -f k8s\misconfigured-app.yaml
```

Apply the manifest, which creates the `compliance` namespace and `kubernetes-scanner` Deployment:

```powershell
kubectl apply -f k8s\kubernetes-scanner.yaml
kubectl create job --from=cronjob/kubernetes-scanner-cronjob -n compliance kubernetes-scanner-manual
```
