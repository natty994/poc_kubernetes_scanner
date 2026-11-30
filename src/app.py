import json
import logging
import os

from kubernetes import client, config

from src.scanner import (
    PrivilegedEscalationScanner,
    ResourceOwnershipScanner,
    Scanner,
    SecretScanner,
)
from src.state import ClusterState

logging.basicConfig(level=logging.INFO)

SCANNERS: tuple[Scanner, ...] = (
    SecretScanner(),
    ResourceOwnershipScanner(),
    PrivilegedEscalationScanner(),
)


def load_kubernetes_config() -> None:
    try:
        logging.info("Loading in-cluster Kubernetes configuration")
        config.load_incluster_config()
    except config.ConfigException:
        logging.info("Falling back to local kubeconfig")
        config.load_kube_config()


def scan():
    load_kubernetes_config()

    apps = client.AppsV1Api()
    rbac = client.RbacAuthorizationV1Api()
    deployments = apps.list_namespaced_deployment(
        namespace=os.getenv("TARGET_NAMESPACE", "app-cluster"),
        watch=False,
    ).items
    bindings = rbac.list_cluster_role_binding(watch=False).items

    logging.info(
        "Retrieved %d deployments and %d cluster role bindings", len(deployments), len(bindings)
    )

    state = ClusterState(deployments=deployments, cluster_role_bindings=bindings)

    findings = []

    for scanner in SCANNERS:
        findings.extend(scanner.scan(state))

    logging.info("Scan completed with %d findings", len(findings))

    return findings


# TODO Need to make sure that this is exported or sent somewhere for further processing
# What is the best medium?
if __name__ == "__main__":
    try:
        print(json.dumps(scan(), indent=2))
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        raise
