"""Unit tests for scripts/pibkit/policies.py (positive and negative fixtures)."""

from __future__ import annotations

import pytest
from pibkit import policies
from pibkit.core import REPO_ROOT

FIX = REPO_ROOT / "tests" / "fixtures"


def rules(findings):
    return {f.rule for f in findings}


def test_compliant_deployment_has_no_findings():
    assert policies.check_k8s_file(FIX / "k8s/compliant-deployment.yaml", "fx") == []


def test_noncompliant_deployment_reports_each_violation():
    found = rules(policies.check_k8s_file(FIX / "k8s/noncompliant-deployment.yaml", "fx"))
    expected = {
        "host-namespaces",
        "host-path",
        "image-tag",
        "privileged",
        "non-root",
        "privilege-escalation",
        "drop-capabilities",
        "read-only-rootfs",
        "resources",
        "probes",
        "no-inline-secrets",
        "seccomp",
        "automount-token",
    }
    assert expected <= found, f"missing: {expected - found}"


def test_exemption_suppresses_only_named_rule():
    assert policies.check_k8s_file(FIX / "k8s/exempt-deployment.yaml", "fx") == []


def test_exemption_without_reason_is_reported():
    doc = policies.load_yaml_docs(FIX / "k8s/exempt-deployment.yaml")[0]
    del doc["metadata"]["annotations"][policies.EXEMPT_REASON_KEY]
    assert "exempt-reason" in rules(policies.check_k8s_doc(doc, "fx"))


def test_cronjob_pod_spec_is_inspected():
    doc = {
        "kind": "CronJob",
        "metadata": {"name": "c"},
        "spec": {"jobTemplate": {"spec": {"template": {"spec": {"containers": [{"name": "x", "image": "busybox"}]}}}}},
    }
    found = rules(policies.check_k8s_doc(doc, "fx"))
    assert {"image-tag", "non-root", "resources"} <= found
    assert "probes" not in found  # probes are only required for long-running workloads


def test_secret_with_real_value_is_flagged_but_placeholder_is_not():
    bad = {"kind": "Secret", "metadata": {"name": "s"}, "stringData": {"password": "s3cr3t-value"}}
    ok = {"kind": "Secret", "metadata": {"name": "s"}, "stringData": {"password": "CHANGE_ME"}}
    assert "no-inline-secrets" in rules(policies.check_k8s_doc(bad, "fx"))
    assert policies.check_k8s_doc(ok, "fx") == []


def test_compliant_compose_passes():
    assert policies.check_compose_file(FIX / "compose/compliant.yaml", "fx") == []


def test_noncompliant_compose_reports_violations():
    found = rules(policies.check_compose_file(FIX / "compose/noncompliant.yaml", "fx"))
    expected = {
        "compose-version",
        "image-tag",
        "privileged",
        "host-network",
        "restart",
        "healthcheck",
        "no-new-privileges",
        "cap-drop",
        "resources",
        "no-inline-secrets",
        "db-exposure",
    }
    assert expected <= found, f"missing: {expected - found}"


@pytest.mark.parametrize(
    ("line", "flagged"),
    [
        ("DB_PASSWORD=CHANGE_ME", False),
        ("DB_PASSWORD=", False),
        ("API_TOKEN=${API_TOKEN}", False),
        ("DB_PASSWORD_FILE=/run/secrets/db", False),
        ("DB_PASSWORD=Pr0duction!", True),
        ("export AWS_SECRET_ACCESS_KEY=abc123def456", True),
        ("LOG_LEVEL=debug", False),
    ],
)
def test_example_secret_placeholders(tmp_path, line, flagged):
    f = tmp_path / ".env.example"
    f.write_text(line + "\n", encoding="utf-8")
    assert bool(policies.check_example_secrets(f, "fx")) is flagged


@pytest.mark.parametrize(
    ("content", "flagged"),
    [
        ("FROM python:3.14.9-slim-trixie AS build\nFROM build\n", False),
        ("FROM python AS build\n", True),
        ("FROM alpine:latest\n", True),
        ("FROM gcr.io/distroless/static@sha256:" + "a" * 64 + "\n", False),
        ("FROM scratch\n", False),
    ],
)
def test_dockerfile_image_pinning(tmp_path, content, flagged):
    f = tmp_path / "Dockerfile"
    f.write_text(content, encoding="utf-8")
    assert bool(policies.check_image_references(f, "fx")) is flagged


def test_compose_image_pinning(tmp_path):
    f = tmp_path / "compose.yaml"
    f.write_text("services:\n  a:\n    image: redis\n  b:\n    image: redis:8.4.8-alpine\n", encoding="utf-8")
    found = policies.check_image_references(f, "fx")
    assert len(found) == 1 and "redis'" in found[0].message
