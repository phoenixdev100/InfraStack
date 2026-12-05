# Object storage stack (Garage)

S3-compatible object storage for backups, build artifacts, and media.
Single-node **development/test** topology - for production use a multi-node
Garage cluster or managed S3 (the S3 API is compatible either way).

## Files

| File | Purpose |
|------|---------|
| `compose.yaml` | garage service, ports, volumes, hardening |
| `garage.toml` | Garage config (RPC, S3 API, admin, metrics) |
| `bootstrap.sh` | First-boot bootstrap: layout, key, bucket (host-side) |
| `.env.example` | Required secrets + tunables |

## Setup

```bash
cp garage.toml.example garage.toml   # fill CHANGE_ME: rpc_secret, admin_token, metrics token
cp .env.example .env                 # S3 creds + ports
docker compose up -d
docker compose ps                    # wait for healthy
./bootstrap.sh                       # creates layout + bucket + key
cat .s3-credentials.env              # S3 creds for clients (gitignored)
```

S3 endpoint: `http://localhost:${GARAGE_S3_PORT:-3900}` (region `garage`, path-style).
Admin API: `http://localhost:3903` with `ADMIN_TOKEN` (Authorization: Bearer).
RPC (3901) and metrics (3902) are internal-only by design.

## Customize

- `GARAGE_BUCKET`, `GARAGE_ACCESS_KEY_ID`, `GARAGE_SECRET_ACCESS_KEY`
- Ports via `GARAGE_S3_PORT` / `GARAGE_ADMIN_PORT`
- For multi-node: change `replication_factor`, `rpc_public_addr`,
  and run `garage layout assign/apply` per node (see Garage docs)

## Validate

```bash
docker compose config          # compose spec
docker compose up -d && docker compose ps   # healthcheck: garage status
```

## Use with restic

```bash
set -a; . ./.s3-credentials.env; set +a
export RESTIC_REPOSITORY="s3:http://localhost:${GARAGE_S3_PORT:-3900}/${S3_BUCKET}"
export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
export RESTIC_PASSWORD=<repo-password>
restic init && restic backup <dir> && restic snapshots && restic check
```

## Security notes

- Secrets only via `.env`/`garage.toml` (gitignored) - never committed. `rpc_secret`/`admin_token`/`metrics auth_token` in `garage.toml.example` are `CHANGE_ME` placeholders - never
  committed. `rpc_secret`/`admin_token` in `garage.toml` are `CHANGE_ME`
  placeholders overwritten at boot from env.
- `cap_drop: [ALL]`, `no-new-privileges`, non-published RPC/metrics ports.
- For production: TLS on the S3 API, private network only, multi-node layout.

## Verified

Runtime-tested on Docker/WSL2: bootstrap creates layout+key+bucket,
`fail2ban`-style hardening applied; restic `init/backup/snapshots/check`
against `s3:` endpoint PASS (see reports/execution-results.md).
