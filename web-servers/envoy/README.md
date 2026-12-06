# Envoy Proxy

| | |
|---|---|
| **Classification** | Production-oriented baseline (static bootstrap); production fleets typically use xDS control planes |
| **Supported versions** | Envoy 1.3x (v3 API only; v2 API was removed). Test image `envoyproxy/envoy:v1.36.x` |
| **Validation** | `envoy --mode validate -c envoy.yaml` in Docker (integration test) |
| **Official docs** | <https://www.envoyproxy.io/docs/envoy/latest/> · [Edge best practices](https://www.envoyproxy.io/docs/envoy/latest/configuration/best_practices/edge) |

## Purpose

L7 proxy designed for service-oriented architectures: dynamic configuration (xDS), advanced load balancing,
outlier detection, circuit breaking, rich observability. It is the data plane of Istio, Envoy Gateway and many
API gateways. Use directly when you need these features at the edge; otherwise use it via a control plane.

## `configs/envoy.yaml` highlights

Implements the upstream *edge proxy best practices*: admin on loopback, buffer limits, request/headers/idle
timeouts, path normalisation, reject header underscores, HTTP/2 stream limits, `use_remote_address`,
overload manager connection cap, active health checks on `/readyz`, outlier detection, circuit breakers,
bounded retries on safe failure types only, JSON access logs, HSTS and security headers.

## Operations

- Hot restart or xDS updates for zero-downtime config changes; rollback by reverting the bootstrap/xDS resource.
- Metrics: `/stats/prometheus` on the admin listener - scrape via a sidecar or bind admin to a private interface.
- Tune circuit-breaker thresholds from measured upstream concurrency; defaults (1024) are placeholders for sizing.

## Known limitations

- Static clusters/listeners only; no rate limiting service or ext_authz configured (see `api-infrastructure/`).
