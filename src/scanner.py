from typing import Protocol

from src.state import ClusterState


class Scanner(Protocol):
    name: str

    def scan(self, state: ClusterState):
        """Scan cluster state and return findings."""
