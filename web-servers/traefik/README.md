# Traefik

| | |
|---|---|
| **Classification** | Production-oriented baseline - requires hostnames, ACME email and dashboard auth |
| **Supported versions** | Traefik v3.x (image `traefik:v3.7.x`); v2 syntax differs (migration guide linked below) |
| **Validation** | YAML lint/syntax (Traefik has no offline `validate` command); runtime check via `traefik --configFile` in Docker |
| **Official docs** | <https://doc.traefik.io/traefik/> · [v2→v3 migration](https://doc.traefik.io/traefik/migration/v2-to-v3/) |

## Purpose

Cloud-native edge router that discovers routes dynamically from Docker labels, Kubernetes Ingress/Gateway API/CRDs
or files, with built-in ACME. Choose it when services come and go frequently and routes should live next to the
service definition. Choose NGINX/HAProxy when you want fully static, reviewable edge configuration.

## Files

| File | Purpose |
|---|---|
| `configs/traefik.yml` | Static config: entrypoints with HTTP→HTTPS redirect, timeouts, file + Docker providers (`exposedByDefault: false`), ACME, Prometheus metrics on loopback, JSON logs with header logging disabled |
| `configs/dynamic/middlewares.yml` | Security headers, rate limit, body limit, router + health-checked service, TLS ≥ 1.2 with strict SNI |

## Security considerations

- **Docker socket:** the Docker provider needs API access, which is root-equivalent. Use a read-only
  socket proxy (e.g. allow only `GET /containers`) instead of mounting `/var/run/docker.sock` directly.
- `acme.json` holds private keys: volume with mode 600, back it up encrypted.
- Never set `api.insecure: true` in shared environments; expose the dashboard through an authenticated router.
- Access logs drop headers by default to avoid logging cookies/tokens.

## Operations

- Dynamic files are hot-reloaded (`watch: true`); static changes require a restart (rolling in HA setups).
- Rollback = revert file; Traefik keeps the last valid dynamic configuration on parse errors (check logs).
- Monitor `traefik_service_requests_total`, `traefik_service_request_duration_seconds` and certificate expiry.

## Known limitations

- ACME with multiple replicas needs shared storage or a DNS-01 + external cert store (or cert-manager on K8s).
- The `rateLimit` middleware is per-instance.
