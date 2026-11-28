import json
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from kubernetes import client, config


@dataclass(frozen=True)
class ClusterState:
    pods: Iterable[object]
    cluster_role_bindings: Iterable[object]


class Scanner(Protocol):
    name: str

    def scan(self, state: ClusterState):
        """Scan cluster state and return findings."""


def load_kubernetes_config() -> None:
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


SCANNERS: tuple[Scanner, ...] = ()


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
