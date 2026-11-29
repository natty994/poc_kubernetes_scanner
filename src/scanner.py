from typing import Protocol

from src.state import ClusterState


class Scanner(Protocol):
    name: str

    def scan(self, state: ClusterState) -> list[dict]: ...


class SecretScanner(Scanner):
    def __init__(self):
        self.name = "SecretScanner"

    # TODO implement secrets scanner for env variables in deployments
    def scan(self, state: ClusterState) -> list[dict]:
        findings = []
        return findings
