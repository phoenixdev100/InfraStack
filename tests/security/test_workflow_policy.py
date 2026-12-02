"""Security policy for GitHub Actions workflows and composite actions.

Guards against the most common CI supply-chain and injection weaknesses:
  * missing/over-broad GITHUB_TOKEN permissions
  * third-party actions referenced by mutable tags instead of commit SHAs
  * pull_request_target (runs untrusted code with secrets)
  * `${{ github.event.* }}` expressions interpolated into shell (script injection)
  * checkout persisting credentials into .git/config
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml")) + sorted((ROOT / "cicd" / "github-actions" / "workflows").glob("*.yml"))
ACTIONS = sorted((ROOT / ".github" / "actions").glob("*/action.yml"))
SHA_PIN = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")
UNTRUSTED = re.compile(r"\$\{\{\s*github\.(event\.(issue|pull_request|comment|review|head_commit|commits)|head_ref)")


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def iter_steps(doc: dict):
    for job in (doc.get("jobs") or {}).values():
        yield from job.get("steps") or []
    yield from ((doc.get("runs") or {}).get("steps") or [])


def iter_uses(doc: dict):
    for job in (doc.get("jobs") or {}).values():
        if "uses" in job:
            yield job["uses"]
    for step in iter_steps(doc):
        if "uses" in step:
            yield step["uses"]


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_top_level_permissions_are_explicit_and_minimal(path):
    doc = load(path)
    assert "permissions" in doc, f"{path.name}: declare top-level permissions (default to contents: read)"
    assert doc["permissions"] not in ("write-all", "read-all"), f"{path.name}: avoid blanket permissions"
    if isinstance(doc["permissions"], dict):
        writes = [k for k, v in doc["permissions"].items() if v == "write"]
        assert not writes, f"{path.name}: grant write scopes per job, not workflow-wide: {writes}"


@pytest.mark.parametrize("path", WORKFLOWS + ACTIONS, ids=lambda p: p.name if p.name != "action.yml" else p.parent.name)
def test_remote_actions_are_pinned_to_commit_sha(path):
    raw = path.read_text(encoding="utf-8")
    for uses in iter_uses(load(path)):
        if uses.startswith("./"):
            continue
        assert SHA_PIN.match(uses), f"{path.name}: '{uses}' must be pinned to a full commit SHA"
        assert re.search(re.escape(uses) + r"\s+#\s*v\d", raw), f"{path.name}: '{uses}' needs a '# vX.Y.Z' comment for Renovate/humans"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_no_pull_request_target(path):
    on = load(path).get(True) or load(path).get("on") or {}
    triggers = on if isinstance(on, (list, dict)) else [on]
    assert "pull_request_target" not in triggers, f"{path.name}: pull_request_target exposes secrets to untrusted code"


@pytest.mark.parametrize("path", WORKFLOWS + ACTIONS, ids=lambda p: p.name if p.name != "action.yml" else p.parent.name)
def test_no_untrusted_expressions_in_run_blocks(path):
    for step in iter_steps(load(path)):
        run = step.get("run", "")
        assert not UNTRUSTED.search(run), f"{path.name}: pass untrusted github.event data via env:, not inline in run:"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_checkout_does_not_persist_credentials(path):
    for step in iter_steps(load(path)):
        if str(step.get("uses", "")).startswith("actions/checkout@"):
            assert (step.get("with") or {}).get("persist-credentials") is False, f"{path.name}: set persist-credentials: false"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_jobs_have_timeouts(path):
    for name, job in (load(path).get("jobs") or {}).items():
        if "uses" in job:
            continue  # reusable workflow call; the callee sets timeouts
        assert "timeout-minutes" in job, f"{path.name}: job '{name}' needs timeout-minutes"
