# Observability stack

Full metrics + logs + traces pipeline, compose-deployable:

```text
app/host ──OTLP──> otel-collector ──> tempo (traces)
                └─> prometheus (metrics remote-write)
                └─> loki (logs)
blackbox ──probes──> targets ──> prometheus
alloy ──docker logs──> loki ; node metrics ──> prometheus
prometheus ──alerts──> alertmanager ──> webhook/pagerduty (files/secrets)
grafana ──provisioned──> prometheus, loki, tempo, alertmanager
```text
## Start

```bash
cp .env.example .env   # set admin password
docker compose up -d
open http://localhost:3000  (admin / $GF_SECURITY_ADMIN_PASSWORD)
```text
## Notes

- Alertmanager receivers read webhook URLs from `/etc/alertmanager/secrets/*`
  files - mount them via a Docker secret or bind mount in real deploys.
- Alloy mounts `/var/run/docker.sock` read-only for container-log discovery.
- All UIs bind `127.0.0.1` only; put a reverse proxy in front for real use.
