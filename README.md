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
docker build -t poc-kubernetes-scanner:latest .
docker run --rm poc-kubernetes-scanner:latest
```
