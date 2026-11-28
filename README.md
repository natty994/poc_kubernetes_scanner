# poc_kubernetes_scanner

A foundation for running a read-only Kubernetes misconfiguration scanner as an CronJob.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```powershell
uv python install
uv pip install -e .
```

## Local checks

```powershell
uv run ruff format .
uv run ruff check .
```

## Add a scanner

Implement a class with `name` and `scan(state)`, then register it in `SCANNERS`.