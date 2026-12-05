"""Unit tests for the reference application (in-process server on an ephemeral port)."""

from __future__ import annotations

import json
import socket
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


@pytest.fixture
def server(monkeypatch):
    monkeypatch.delenv("READINESS_DEPENDENCIES", raising=False)
    srv = app.serve(port=0, host="127.0.0.1")
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", srv
    srv.shutdown()
    srv.server_close()


def get(url: str) -> tuple[int, str, dict]:
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:  # noqa: S310 - localhost test
            return resp.status, resp.read().decode(), dict(resp.headers)
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode(), dict(err.headers)


def test_healthz_and_index(server):
    base, _ = server
    status, body, headers = get(base + "/healthz")
    assert status == 200 and json.loads(body) == {"status": "ok"}
    assert headers["X-Content-Type-Options"] == "nosniff"
    status, body, _ = get(base + "/")
    assert status == 200 and json.loads(body)["service"] == "reference-app"


def test_readyz_without_dependencies_is_ready(server):
    base, _ = server
    assert get(base + "/readyz")[0] == 200


def test_readyz_fails_when_dependency_unreachable(server, monkeypatch):
    base, _ = server
    with socket.socket() as s:  # find a port that is closed
        s.bind(("127.0.0.1", 0))
        closed = s.getsockname()[1]
    monkeypatch.setenv("READINESS_DEPENDENCIES", f"tcp://127.0.0.1:{closed}")
    status, body, _ = get(base + "/readyz")
    assert status == 503 and json.loads(body)["status"] == "not ready"


def test_readyz_reports_draining(server):
    base, srv = server
    srv.draining = True
    assert get(base + "/readyz")[0] == 503


def test_redis_ping_protocol(monkeypatch):
    """A fake Redis server verifies AUTH + PING handling."""
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    seen = []

    def fake_redis():
        conn, _ = listener.accept()
        with conn:
            for reply in (b"+OK\r\n", b"+PONG\r\n"):
                seen.append(conn.recv(64))
                conn.sendall(reply)

    t = threading.Thread(target=fake_redis, daemon=True)
    t.start()
    ok, detail = app.check_dependency(f"redis://:s3cret@127.0.0.1:{port}")
    t.join(2)
    listener.close()
    assert ok, detail
    assert seen[0] == b"AUTH s3cret\r\n" and seen[1] == b"PING\r\n"


def test_invalid_dependency_spec():
    assert app.check_dependency("tcp://nohostport")[0] is False


def test_work_endpoint_caps_and_validates(server):
    base, _ = server
    status, body, _ = get(base + "/api/v1/work?ms=100000")
    assert status == 200 and json.loads(body)["worked_ms"] == app.MAX_WORK_MS
    assert get(base + "/api/v1/work?ms=abc")[0] == 400


def test_unknown_route_and_method(server):
    base, _ = server
    assert get(base + "/nope")[0] == 404
    req = urllib.request.Request(base + "/", method="POST", data=b"{}")  # noqa: S310 - localhost test
    with pytest.raises(urllib.error.HTTPError) as err:
        urllib.request.urlopen(req, timeout=5)  # noqa: S310 - localhost test
    assert err.value.code == 405


def test_metrics_exposition(server):
    base, _ = server
    get(base + "/healthz")
    get(base + "/nope")
    status, body, headers = get(base + "/metrics")
    assert status == 200 and headers["Content-Type"].startswith("text/plain")
    assert 'http_requests_total{method="GET",route="/healthz",status="200"}' in body
    assert 'route="other",status="404"' in body  # unknown paths collapse to one label (bounded cardinality)
    assert 'http_request_duration_seconds_bucket{route="/healthz",le="+Inf"}' in body
    assert "app_info{" in body
