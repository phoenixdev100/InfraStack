# Reference app

Dependency-free Python HTTP service - the workload deployed by every
stack, manifest, and chart in this repo.

## Endpoints

| Path | Purpose |
|------|---------|
| `GET /healthz` | Liveness - process is up |
| `GET /readyz` | Readiness - dependencies reachable (fails during drain) |
| `GET /metrics` | Prometheus metrics exposition |
| `POST /echo` | Echo request body (demo) |
| `GET /api/v1/items` | Paginated list (demo) |

## Configuration

Env vars or `APP_CONFIG_FILE` (YAML/JSON per `config-formats/` schema):
`APP_ENVIRONMENT`, `APP_CONFIG_FILE`, `SHUTDOWN_DRAIN_SECONDS`.

## Graceful shutdown

`SHUTDOWN_DRAIN_SECONDS` delays listener close after SIGTERM: readiness
fails first (stops new traffic), then the listener drains in-flight
requests before exit. Kubernetes `terminationGracePeriodSeconds` must
exceed drain + margin.

## Tests

```bash
python -m pytest apps/reference-app/tests -v
```

## Docker

```bash
docker build -t pib/reference-app:1.0.0 apps/reference-app
```
