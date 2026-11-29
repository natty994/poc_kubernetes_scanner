from collections.abc import Iterable
from dataclasses import dataclass

from kubernetes import client


@dataclass(frozen=True)
class ClusterState:
    deployments: Iterable[client.V1Deployment]
    cluster_role_bindings: Iterable[client.V1ClusterRoleBinding]
