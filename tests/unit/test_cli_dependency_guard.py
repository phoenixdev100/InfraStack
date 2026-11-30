"""Regression: pib.py must fail friendly (no traceback) on missing deps."""

from __future__ import annotations

import importlib.abc
import runpy
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PIB = REPO / "scripts" / "pib.py"


class _BlockYaml(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == "yaml" or name.startswith("yaml."):
            raise ModuleNotFoundError("No module named 'yaml'")
        return None


def _purge_pibkit() -> None:
    for mod in [m for m in sys.modules if m == "pibkit" or m.startswith("pibkit.")]:
        del sys.modules[mod]


def test_missing_dependency_friendly_message(capsys):
    blocker = _BlockYaml()
    sys.meta_path.insert(0, blocker)
    _purge_pibkit()
    try:
        with pytest.raises(SystemExit) as exc:
            runpy.run_path(str(PIB), run_name="__main__")
    finally:
        sys.meta_path.remove(blocker)
        _purge_pibkit()
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "missing dependency" in err
    assert "pip install -r requirements/dev.txt" in err
    assert "Traceback" not in err


def test_cli_works_with_dependencies(capsys):
    _purge_pibkit()
    with pytest.raises(SystemExit):
        runpy.run_path(str(PIB), run_name="__main__")
    # no args -> argparse exits 2, but importantly no missing-dep message
    assert "missing dependency" not in capsys.readouterr().err
