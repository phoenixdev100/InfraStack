"""k6 load test orchestration for the reference app.

Requires: k6 binary + a locally running reference app on :8080.
Skips gracefully when either is unavailable -> reported NOT RUN.

The k6 script itself lives at tests/performance/reference-app.k6.js.
"""

import json
import shutil
import subprocess
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
K6_SCRIPT = Path(__file__).parent / "reference-app.k6.js"
APP_URL = "http://localhost:8080"


def k6_available():
    return shutil.which("k6") is not None


def app_running():
    try:
        urllib.request.urlopen(f"{APP_URL}/healthz", timeout=2)
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not k6_available() or not app_running(),
    reason="k6 or local reference app not available",
)


def test_k6_smoke_load():
    """Run k6 smoke test: 10 VUs for 30s, assert error rate <5%."""
    result = subprocess.run(
        [
            "k6",
            "run",
            "--vus",
            "10",
            "--duration",
            "30s",
            "--summary-export",
            "/tmp/k6-summary.json",
            str(K6_SCRIPT),
        ],
        capture_output=True,
        text=True,
        timeout=120,
        env={"K6_BASE_URL": APP_URL, "PATH": "/usr/bin:/bin:/usr/local/bin"},
    )
    assert result.returncode == 0, f"k6 failed:\n{result.stdout}\n{result.stderr}"

    # Parse summary for error rate
    summary_path = Path("/tmp/k6-summary.json")
    if summary_path.exists():
        data = json.loads(summary_path.read_text())
        metrics = data.get("metrics", {})
        http_req_failed = metrics.get("http_req_failed", {})
        rate = http_req_failed.get("values", {}).get("rate", 0)
        assert rate < 0.05, f"error rate {rate:.2%} exceeds 5% threshold"
