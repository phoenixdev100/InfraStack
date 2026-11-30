"""Shared pytest configuration: make repository tooling importable."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "scripts", ROOT / "scripts" / "setup"):
    sys.path.insert(0, str(p))
