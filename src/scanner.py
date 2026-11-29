from fnmatch import fnmatch
from typing import Protocol

from src.state import ClusterState


class Scanner(Protocol):
    name: str
    findings: list[dict]

    def scan(self, state: ClusterState) -> list[dict]: ...


# Indentify potentially sensitive environment variables that may contain secrets
class SecretScanner(Scanner):
    def __init__(self):
        self.name = "SecretScanner"
        self.findings = []
        self.SENSITIVE_GLOBS = ["*PASSWORD*", "*SECRET*", "*TOKEN*", "*API*KEY*", "*PRIVATE*KEY*"]

    def scan(self, state: ClusterState) -> list[dict]:
        for deployment in state.deployments:
            for container in deployment.spec.template.spec.containers:
                for env in container.env:
                    env_var = (env.name or "").casefold()

                    if not any(
                        fnmatch(env_var, pattern.casefold()) for pattern in self.SENSITIVE_GLOBS
                    ):
                        continue

                    if env.value:
                        self.findings.append(
                            {
                                "scanner": self.name,
                                "deployment": deployment.metadata.name,
                                "namespace": deployment.metadata.namespace,
                                "container": container.name,
                                "value": env_var,
                                "issue": "Sensitive env var set with inline value",
                            }
                        )
        return self.findings
