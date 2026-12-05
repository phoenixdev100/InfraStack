# Web application stack

Local end-to-end stack: **nginx (unprivileged) -> reference-app -> PostgreSQL + Redis**.

## Quick start

```bash
cp .env.example .env          # fill in passwords
docker compose up -d --build
curl http://localhost/healthz
```

## Design notes

- `backend` network is `internal: true` - data services have no outbound internet access.
- PostgreSQL/Redis publish only on `127.0.0.1` (policy-enforced).
- All services: `cap_drop: [ALL]`, `no-new-privileges`, memory limits, healthchecks.
- App runs `read_only` with a tmpfs `/tmp`.
- NGINX runs the **unprivileged** image (UID 101) and proxies to `app:8080`.

## Validation

```bash
python scripts/pib.py run validate   # compose-policy + image-pinning
python scripts/pib.py run lint       # hadolint on the app Dockerfile
```
