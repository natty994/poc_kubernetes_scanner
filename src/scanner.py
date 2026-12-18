from fnmatch import fnmatch
from typing import Protocol

from src.state import ClusterState


class Scanner(Protocol):
    name: str
    findings: list[dict]

    def scan(self, state: ClusterState) -> list[dict]: ...


# Indentify potentially sensitive environment variables that may contain secrets
class EnvironmentSecretScanner(Scanner):
    def __init__(self):
        self.name = "EnvironmentSecretScanner"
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
                                "variable": env_var,
                                "issue": "Sensitive environment variable found",
                            }
                        )
        return self.findings


# Identify deployments missing required tags to enforce ownership
class ResourceOwnershipScanner(Scanner):
    def __init__(self):
        self.name = "ResourceOwnershipScanner"
        self.findings = []
        self.REQUIRED_TAGS = ["team"]

    def scan(self, state: ClusterState) -> list[dict]:
        for deployment in state.deployments:
            for req in self.REQUIRED_TAGS:
                labels = deployment.metadata.labels or {}
                if req not in labels:
                    self.findings.append(
                        {
                            "scanner": self.name,
                            "deployment": deployment.metadata.name,
                            "namespace": deployment.metadata.namespace,
                            "label": req,
                            "issue": "Missing required owner for resource",
                        }
                    )
        return self.findings


# Ensure container security context is checked for privilege escalation to guard security
class PrivilegedEscalationScanner(Scanner):
    def __init__(self):
        self.name = "PrivilegedEscalationScanner"
        self.findings = []

    def scan(self, state: ClusterState) -> list[dict]:
        for deployment in state.deployments:
            for container in deployment.spec.template.spec.containers:
                # Check to verify that root cannot be assumed from within the container
                if container.security_context.allow_privilege_escalation is not False:
                    self.findings.append(
                        {
                            "scanner": self.name,
                            "deployment": deployment.metadata.name,
                            "namespace": deployment.metadata.namespace,
                            "container": container.name,
                            "issue": "Container allows privilege escalation",
                        }
                    )
                # Adding check to verify container is not running as root
                if container.security_context.privileged is not False:
                    self.findings.append(
                        {
                            "scanner": self.name,
                            "deployment": deployment.metadata.name,
                            "namespace": deployment.metadata.namespace,
                            "container": container.name,
                            "issue": "Container is running as root",
                        }
                    )
        return self.findings
