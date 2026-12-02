"""Reference workload used by every stack, manifest and load test in this repository.

Deliberately dependency-free (Python standard library only) so it builds into a
tiny, easily scanned image and runs anywhere for tests.

Endpoints
  GET /               JSON greeting with environment and version
  GET /healthz        liveness  - the process is serving requests
  GET /readyz         readiness - all configured dependencies are reachable
  GET /metrics        Prometheus text exposition format
  GET /api/v1/work    simulated CPU work (?ms=N, capped) for load testing

Configuration (environment variables)
  APP_PORT                  listen port (default 8080)
  APP_ENV                   development | staging | production
  APP_LOG_LEVEL             debug | info | warning | error
  APP_VERSION               reported version (default from VERSION constant)
  READINESS_DEPENDENCIES    comma separated: tcp://host:port, redis://[:password@]host:port
  REDIS_PASSWORD_FILE       optional file containing the Redis password (Docker/K8s secret)
  SHUTDOWN_DRAIN_SECONDS    after SIGTERM keep serving (with /readyz failing) this long so
                            load balancers deregister the pod, then stop accepting and
                            finish in-flight requests (default 0; 5 in Kubernetes)
"""

from __future__ import annotations

import json
import logging
import os
import signal
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "1.0.0"
BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
MAX_WORK_MS = 200
MAX_BODY_BYTES = 1_048_576
DEP_TIMEOUT_S = 1.0


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname.lower(),
            "msg": record.getMessage(),
            "logger": record.name,
        }
        payload.update(getattr(record, "fields", {}))
        return json.dumps(payload, separators=(",", ":"))


log = logging.getLogger("reference-app")


class Metrics:
    """Minimal thread-safe Prometheus counters and histograms."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.requests: dict[tuple[str, str, int], int] = {}
        self.hist: dict[str, list[int]] = {}
        self.hist_sum: dict[str, float] = {}
        self.in_flight = 0

    def observe(self, method: str, route: str, status: int, seconds: float) -> None:
        with self._lock:
            key = (method, route, status)
            self.requests[key] = self.requests.get(key, 0) + 1
            counts = self.hist.setdefault(route, [0] * (len(BUCKETS) + 1))
            for i, bound in enumerate(BUCKETS):
                if seconds <= bound:
                    counts[i] += 1
            counts[-1] += 1
            self.hist_sum[route] = self.hist_sum.get(route, 0.0) + seconds

    def render(self) -> str:
        lines = [
            "# HELP app_info Static application information.",
            "# TYPE app_info gauge",
            f'app_info{{version="{os.environ.get("APP_VERSION", VERSION)}",env="{os.environ.get("APP_ENV", "development")}"}} 1',
            "# HELP http_requests_total Total HTTP requests by method, route and status.",
            "# TYPE http_requests_total counter",
        ]
        with self._lock:
            for (method, route, status), n in sorted(self.requests.items()):
                lines.append(f'http_requests_total{{method="{method}",route="{route}",status="{status}"}} {n}')
            lines += [
                "# HELP http_request_duration_seconds Request latency by route.",
                "# TYPE http_request_duration_seconds histogram",
            ]
            for route, counts in sorted(self.hist.items()):
                for bound, c in zip(BUCKETS, counts, strict=False):
                    lines.append(f'http_request_duration_seconds_bucket{{route="{route}",le="{bound}"}} {c}')
                lines.append(f'http_request_duration_seconds_bucket{{route="{route}",le="+Inf"}} {counts[-1]}')
                lines.append(f'http_request_duration_seconds_sum{{route="{route}"}} {self.hist_sum[route]:.6f}')
                lines.append(f'http_request_duration_seconds_count{{route="{route}"}} {counts[-1]}')
            lines += [
                "# HELP http_requests_in_flight Requests currently being served.",
                "# TYPE http_requests_in_flight gauge",
                f"http_requests_in_flight {self.in_flight}",
            ]
        return "\n".join(lines) + "\n"


METRICS = Metrics()


def _redis_password() -> str | None:
    path = os.environ.get("REDIS_PASSWORD_FILE")
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()
    return None


def check_dependency(spec: str) -> tuple[bool, str]:
    """Return (ok, detail) for tcp://host:port or redis://[:password@]host:port."""
    url = urlparse(spec.strip())
    host, port = url.hostname, url.port
    if not host or not port:
        return False, f"invalid dependency spec {spec!r}"
    try:
        with socket.create_connection((host, port), timeout=DEP_TIMEOUT_S) as sock:
            if url.scheme == "redis":
                sock.settimeout(DEP_TIMEOUT_S)
                password = unquote(url.password) if url.password else _redis_password()
                if password:
                    sock.sendall(f"AUTH {password}\r\n".encode())
                    if not sock.recv(64).startswith(b"+OK"):
                        return False, f"{host}:{port} redis AUTH failed"
                sock.sendall(b"PING\r\n")
                if not sock.recv(64).startswith(b"+PONG"):
                    return False, f"{host}:{port} redis PING failed"
        return True, f"{host}:{port} ok"
    except OSError as exc:
        return False, f"{host}:{port} {exc.__class__.__name__}"


def dependencies() -> list[str]:
    return [d for d in os.environ.get("READINESS_DEPENDENCIES", "").split(",") if d.strip()]


class Handler(BaseHTTPRequestHandler):
    server_version = "reference-app"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = 30  # per-connection socket timeout (slowloris protection)

    def log_message(self, fmt: str, *args) -> None:  # replaced by structured access log
        pass

    def _send(self, status: int, body: bytes, ctype: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode())

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        start = time.perf_counter()
        url = urlparse(self.path)
        route = url.path if url.path in ROUTES else "other"
        with METRICS._lock:
            METRICS.in_flight += 1
        status = 500
        try:
            status = ROUTES.get(url.path, Handler.not_found)(self, parse_qs(url.query))
        finally:
            elapsed = time.perf_counter() - start
            with METRICS._lock:
                METRICS.in_flight -= 1
            METRICS.observe(self.command, route, status, elapsed)
            if route not in ("/healthz", "/readyz", "/metrics") or status >= 400:
                log.info(
                    "request",
                    extra={
                        "fields": {
                            "method": self.command,
                            "path": url.path,
                            "status": status,
                            "duration_ms": round(elapsed * 1000, 2),
                            "remote": self.client_address[0],
                        }
                    },
                )

    def do_POST(self) -> None:
        start = time.perf_counter()
        url = urlparse(self.path)
        route = url.path if url.path in POST_ROUTES else "other"
        with METRICS._lock:
            METRICS.in_flight += 1
        status = 500
        try:
            handler = POST_ROUTES.get(url.path)
            status = handler(self) if handler else 405
            if status == 405:
                self._json(405, {"error": "method not allowed"})
        finally:
            elapsed = time.perf_counter() - start
            with METRICS._lock:
                METRICS.in_flight -= 1
            METRICS.observe(self.command, route, status, elapsed)

    do_PUT = do_DELETE = do_PATCH = do_POST

    # ---- routes ------------------------------------------------------------
    def index(self, _q) -> int:
        self._json(
            200,
            {
                "service": "reference-app",
                "version": os.environ.get("APP_VERSION", VERSION),
                "env": os.environ.get("APP_ENV", "development"),
            },
        )
        return 200

    def healthz(self, _q) -> int:
        self._json(200, {"status": "ok"})
        return 200

    def readyz(self, _q) -> int:
        if getattr(self.server, "draining", False):
            self._json(503, {"status": "draining"})
            return 503
        results = [check_dependency(d) for d in dependencies()]
        ok = all(r[0] for r in results)
        status = 200 if ok else 503
        self._json(status, {"status": "ready" if ok else "not ready", "checks": [r[1] for r in results]})
        return status

    def metrics(self, _q) -> int:
        self._send(200, METRICS.render().encode(), "text/plain; version=0.0.4; charset=utf-8")
        return 200

    def work(self, q) -> int:
        try:
            ms = min(max(int(q.get("ms", ["5"])[0]), 0), MAX_WORK_MS)
        except ValueError:
            self._json(400, {"error": "ms must be an integer"})
            return 400
        deadline = time.perf_counter() + ms / 1000
        n = 0
        while time.perf_counter() < deadline:
            n += 1
        self._json(200, {"worked_ms": ms, "iterations": n})
        return 200

    def not_found(self, _q) -> int:
        self._json(404, {"error": "not found"})
        return 404

    def echo(self) -> int:
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY_BYTES:
            self._json(413, {"error": "body too large"})
            return 413
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._json(400, {"error": "invalid JSON"})
            return 400
        self._json(200, body)
        return 200

    def items(self, q) -> int:
        try:
            limit = min(max(int(q.get("limit", ["20"])[0]), 1), 100)
        except ValueError:
            self._json(400, {"error": "limit must be an integer"})
            return 400
        cursor = q.get("cursor", [""])[0]
        start = int(cursor) if cursor.isdigit() else 0
        items = [{"id": i, "name": f"item-{i}"} for i in range(start, start + limit)]
        next_cursor = str(start + limit) if start + limit < 1000 else ""
        self._json(200, {"items": items, "next_cursor": next_cursor or None})
        return 200


ROUTES = {
    "/": Handler.index,
    "/healthz": Handler.healthz,
    "/readyz": Handler.readyz,
    "/metrics": Handler.metrics,
    "/api/v1/work": Handler.work,
    "/api/v1/items": Handler.items,
}

POST_ROUTES = {
    "/echo": Handler.echo,
}


class Server(ThreadingHTTPServer):
    daemon_threads = False  # let in-flight requests finish during shutdown
    block_on_close = True
    request_queue_size = 128
    draining = False


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=os.environ.get("APP_LOG_LEVEL", "info").upper(), handlers=[handler], force=True)


def serve(port: int | None = None, host: str = "0.0.0.0") -> Server:  # noqa: S104 - container listens on all interfaces
    port = int(os.environ.get("APP_PORT", "8080")) if port is None else port
    return Server((host, port), Handler)


def main() -> int:
    configure_logging()
    server = serve()
    drain = float(os.environ.get("SHUTDOWN_DRAIN_SECONDS", "0"))

    def stop_after_drain():
        time.sleep(drain)
        server.shutdown()

    def shutdown(signum, _frame):
        log.info("shutdown requested", extra={"fields": {"signal": signum, "drain_s": drain}})
        server.draining = True  # readiness fails first so load balancers stop routing
        threading.Thread(target=stop_after_drain, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    log.info("listening", extra={"fields": {"port": server.server_address[1], "deps": len(dependencies())}})
    server.serve_forever(poll_interval=0.5)
    server.server_close()
    log.info("stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
