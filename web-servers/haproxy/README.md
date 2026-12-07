# HAProxy

| | |
|---|---|
| **Classification** | Production-oriented baseline - requires certificates and backend inventory |
| **Supported versions** | HAProxy 3.0 LTS (image `haproxy:3.0.31-alpine`); syntax used is valid for 2.8+ |
| **Validation** | `haproxy -c -f haproxy.cfg` in the pinned image (Docker integration test) |
| **Official docs** | <https://docs.haproxy.org/3.0/configuration.html> |

## Purpose

High-performance L4/L7 load balancer. Choose it for **very high connection counts, precise load-balancing
algorithms, stick tables (rate limiting/abuse detection) and rich health checks** in front of VM or
container pools. Prefer NGINX/Caddy for static content, Envoy for service-mesh/xDS use cases.

## What `configs/haproxy.cfg` provides

- HTTP→HTTPS redirect, TLS 1.2+ (Mozilla intermediate), ALPN h2/http1.1, no TLS tickets.
- Slowloris protection (`timeout http-request`), bounded queues, `retries` + `redispatch`.
- Stick-table rate limiting (429 above ~20 r/s per IP averaged over 10 s).
- Active health checks against `/readyz`, `leastconn` balancing, per-server `maxconn`.
- Runtime DNS resolution (`resolvers`, `init-addr last,libc,none`) so startup does not fail if a backend is absent.
- Built-in Prometheus exporter and stats page bound to **127.0.0.1:8404** only.

## Operations

- **Hitless reload:** `haproxy -c -f cfg && kill -USR2 <master-pid>` (master-worker mode) or `systemctl reload haproxy`.
- **Drain a server:** `echo "set server be_app/app1 state drain" | socat stdio /tmp/haproxy.sock`.
- **Rollback:** revert config, validate, reload.
- **Sizing:** `maxconn` (global) ≤ file-descriptor limit / 2; per-server `maxconn` protects backends - derive from backend
  saturation point measured with load tests.

## Security considerations

- The stats socket grants admin control - keep it on a private path with mode 600.
- Strip `Server`, add HSTS/nosniff/frame headers; deny `/metrics` at the edge.
- When behind another LB, use the PROXY protocol (`accept-proxy`) rather than trusting `X-Forwarded-For`.

## Known limitations

- Certificates are file-based here; automate renewal (ACME client + `set ssl cert` via runtime API or reload).
- The stick table is local per instance; use `peers` to share state across an HA pair.
