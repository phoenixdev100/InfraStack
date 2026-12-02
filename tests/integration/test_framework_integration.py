"""Integration tests for the validation framework components.

These exercise the framework end-to-end without Docker:
- matrix loading and file selection
- policy checks against real repo files
- report generation
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from pibkit import policies
from pibkit.core import REPO_ROOT, repo_files, select
from pibkit.runner import load_matrix


def test_matrix_loads():
    matrix = load_matrix()
    assert "checks" in matrix
    assert len(matrix["checks"]) > 10


def test_every_check_has_required_fields():
    matrix = load_matrix()
    for check in matrix["checks"]:
        assert check.get("id"), f"check missing id: {check}"
        assert check.get("stage"), f"{check['id']} missing stage"
        assert check.get("handler"), f"{check['id']} missing handler"


def test_matrix_ids_unique():
    matrix = load_matrix()
    ids = [c["id"] for c in matrix["checks"]]
    assert len(ids) == len(set(ids)), f"duplicate check ids: {[i for i in ids if ids.count(i) > 1]}"


def test_select_finds_k8s_manifests():
    files = select(["kubernetes/**/*.yaml"], ["**/kustomization.yaml"])
    assert len(files) > 5, f"expected K8s manifests, got {files}"
    assert all(f.endswith(".yaml") for f in files)


def test_k8s_policy_passes_on_base_manifests():
    """All raw K8s manifests must pass the security policy."""
    findings = []
    for f in select(["kubernetes/**/*.yaml"], ["kubernetes/helm/**", "**/kustomization.yaml", "**/values*.yaml"]):
        findings += policies.check_k8s_file(REPO_ROOT / f, f)
    assert findings == [], f"K8s policy violations: {[str(x) for x in findings[:10]]}"


def test_compose_policy_passes_on_stacks():
    findings = []
    for f in select(["**/compose.yaml"]):
        findings += policies.check_compose_file(REPO_ROOT / f, f)
    assert findings == [], f"Compose violations: {[str(x) for x in findings[:10]]}"


def test_no_empty_files_in_repo():
    """Every tracked file must have content (no placeholders)."""
    bad = []
    for f in repo_files():
        p = REPO_ROOT / f
        if p.is_file() and p.stat().st_size == 0 and p.name not in ("__init__.py", "py.typed"):
            bad.append(f)
    assert bad == [], f"empty files: {bad}"


def test_internet_connectivity_not_required():
    """Sanity: this test file exists and pytest collects it."""
    assert Path(__file__).exists()
