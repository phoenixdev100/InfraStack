"""End-to-end tests against the docker compose stacks.

Requires Docker. Skips gracefully (pytest.skip) when docker is unavailable,
which the matrix reports as NOT RUN.
"""

import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
STACKS = {
    "web-app": REPO / "stacks" / "web-app-stack",
    "observability": REPO / "stacks" / "observability-stack",
}


def docker_available():
    return shutil.which("docker") is not None


pytestmark = pytest.mark.skipif(not docker_available(), reason="docker not available")


@pytest.fixture(scope="module")
def web_app_stack():
    """Bring up web-app-stack, yield base URL, tear down after."""
    env_file = STACKS["web-app"] / ".env"
    if not env_file.exists():
        env_file.write_text("POSTGRES_PASSWORD=test-pass-123\nREDIS_PASSWORD=test-pass-456\nEDGE_PORT=8080\n")
    subprocess.run(
        ["docker", "compose", "-f", "compose.yaml", "up", "-d", "--build"],
        cwd=STACKS["web-app"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    base = "http://localhost:8080"
    # Wait for edge to be healthy
    for _ in range(60):
        try:
            urllib.request.urlopen(f"{base}/healthz", timeout=2)
            break
        except Exception:
            time.sleep(2)
    else:
        subprocess.run(["docker", "compose", "down"], cwd=STACKS["web-app"], capture_output=True)
        pytest.fail("web-app-stack did not become healthy in 120s")
    yield base
    subprocess.run(["docker", "compose", "down", "-v"], cwd=STACKS["web-app"], capture_output=True)


def test_healthz(web_app_stack):
    r = urllib.request.urlopen(f"{web_app_stack}/healthz", timeout=5)
    assert r.status == 200


def test_readyz(web_app_stack):
    r = urllib.request.urlopen(f"{web_app_stack}/readyz", timeout=5)
    assert r.status == 200


def test_metrics_endpoint(web_app_stack):
    r = urllib.request.urlopen(f"{web_app_stack}/metrics", timeout=5)
    body = r.read().decode()
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body


def test_echo_endpoint(web_app_stack):
    import json

    req = urllib.request.Request(
        f"{web_app_stack}/echo",
        data=json.dumps({"hello": "world"}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    r = urllib.request.urlopen(req, timeout=5)
    assert r.status == 200
    assert json.loads(r.read())["hello"] == "world"
