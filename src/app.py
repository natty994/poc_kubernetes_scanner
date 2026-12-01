import json
import logging
import os

from kubernetes import client, config

from src.scanner import (
    EnvironmentSecretScanner,
    PrivilegedEscalationScanner,
    ResourceOwnershipScanner,
    Scanner,
)
from src.state import ClusterState

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SCANNERS: tuple[Scanner, ...] = (
    EnvironmentSecretScanner(),
    ResourceOwnershipScanner(),
    PrivilegedEscalationScanner(),
)


def load_kubernetes_config() -> None:
    try:
        logger.info("Loading in-cluster Kubernetes configuration")
        config.load_incluster_config()
    except config.ConfigException:
        logger.info("Falling back to local kubeconfig")
        config.load_kube_config()


def scan():

    findings = []

    load_kubernetes_config()

    apps = client.AppsV1Api()
    rbac = client.RbacAuthorizationV1Api()
    deployments = apps.list_namespaced_deployment(
        namespace=os.getenv("TARGET_NAMESPACE", "apps"),
        watch=False,
    ).items
    bindings = rbac.list_cluster_role_binding(watch=False).items

    logger.info(
        "Retrieved %d deployments and %d cluster role bindings",
        len(deployments),
        len(bindings),
    )

    state = ClusterState(deployments=deployments, cluster_role_bindings=bindings)

    for scanner in SCANNERS:
        findings.extend(scanner.scan(state))

    logger.info("Scan completed with %d findings", len(findings))

    return findings


# TODO Need to make sure that this is exported or sent somewhere for further processing
# What is the best medium?
if __name__ == "__main__":
    try:
        print(json.dumps(scan(), indent=2))
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        raise
