"""Unit tests for glob matching and result plumbing in scripts/pibkit/core.py."""

from __future__ import annotations

import pytest
from pibkit.core import FAIL, NOT_RUN, glob_regex, matches


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("**/*.yaml", "a.yaml", True),
        ("**/*.yaml", "a/b/c.yaml", True),
        ("**/*.yaml", "a/b/c.yml", False),
        ("**/*.{yml,yaml}", "x/y.yml", True),
        ("kubernetes/**", "kubernetes/a/b.yaml", True),
        ("kubernetes/*/x.yaml", "kubernetes/a/b/x.yaml", False),
        ("**/Dockerfile", "Dockerfile", True),
        ("**/Dockerfile", "apps/x/Dockerfile", True),
        ("**/Dockerfile.*", "apps/x/Dockerfile.dev", True),
        ("kubernetes/helm/charts/*/templates/**", "kubernetes/helm/charts/app/templates/d.yaml", True),
        ("file?.txt", "file1.txt", True),
        ("file?.txt", "file12.txt", False),
    ],
)
def test_glob_regex(pattern, path, expected):
    assert bool(glob_regex(pattern).match(path)) is expected


def test_matches_any():
    assert matches("a/b.sh", ["**/*.py", "**/*.sh"])
    assert not matches("a/b.rb", ["**/*.py", "**/*.sh"])


def test_missing_tool_is_reported_as_not_run():
    from pibkit import runner

    check = {
        "id": "fake",
        "stage": "lint",
        "handler": "command",
        "mode": "once",
        "args": {"command": ["{tool:definitely-not-installed-tool}"]},
    }
    result = runner.run_check(check)
    assert result.status == NOT_RUN
    assert "definitely-not-installed-tool" in result.details[0]


def test_crashing_handler_is_a_failure(monkeypatch):
    from pibkit import runner

    def boom(check, files):
        raise RuntimeError("kaboom")

    monkeypatch.setitem(runner.HANDLERS, "boom", boom)
    result = runner.run_check({"id": "x", "stage": "lint", "handler": "boom", "mode": "once"})
    assert result.status == FAIL
    assert "kaboom" in result.details[0]


def test_matrix_references_only_known_handlers():
    from pibkit.handlers import HANDLERS
    from pibkit.runner import load_matrix

    matrix = load_matrix()
    ids = [c["id"] for c in matrix["checks"]]
    assert len(ids) == len(set(ids)), "duplicate check ids"
    for c in matrix["checks"]:
        assert c["handler"] in HANDLERS, f"{c['id']}: unknown handler {c['handler']}"
        assert c["stage"] in {"lint", "validate", "security", "docs", "unit", "integration", "e2e", "performance"}
