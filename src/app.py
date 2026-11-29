import json

from kubernetes import client, config

from src.scanner import Scanner
from src.state import ClusterState

SCANNERS: tuple[Scanner, ...] = ()


def load_kubernetes_config() -> None:
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


def run_scan():
    load_kubernetes_config()
    core = client.CoreV1Api()
    rbac = client.RbacAuthorizationV1Api()
    pods = core.list_pod_for_all_namespaces(watch=False).items
    bindings = rbac.list_cluster_role_binding(watch=False).items

    state = ClusterState(pods=pods, cluster_role_bindings=bindings)
    findings = []
    for scanner in SCANNERS:
        findings.extend(scanner.scan(state))

    return


if __name__ == "__main__":
    try:
        print(json.dumps(run_scan(), indent=2))
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        raise
