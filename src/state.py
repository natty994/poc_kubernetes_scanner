from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class ClusterState:
    deployments: Iterable[object]
    cluster_role_bindings: Iterable[object]
