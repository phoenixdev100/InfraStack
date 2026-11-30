"""Unit tests for scripts/release/changelog_section.py."""

from __future__ import annotations

import importlib.util

from pibkit.core import REPO_ROOT

_spec = importlib.util.spec_from_file_location("changelog_section", REPO_ROOT / "scripts/release/changelog_section.py")
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

TEXT = """# Changelog

## [Unreleased]

## [1.1.0] - 2026-01-02
### Added
- thing

## [1.0.0] - 2026-01-01
- first
"""


def test_extracts_requested_section_only():
    assert mod.section(TEXT, "v1.1.0") == "### Added\n- thing"
    assert mod.section(TEXT, "1.0.0") == "- first"


def test_missing_section_returns_none():
    assert mod.section(TEXT, "v9.9.9") is None
