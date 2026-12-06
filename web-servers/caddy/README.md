# Caddy

| | |
|---|---|
| **Classification** | Production-oriented baseline (`Caddyfile`); development-only (`Caddyfile.dev`) |
| **Supported versions** | Caddy 2.11.x (tested with 2.11.9). Image: `caddy:2.11.9-alpine` |
| **Validation** | `caddy validate` + `caddy fmt` (executed locally and in CI), Compose policy, e2e stack |
| **Official docs** | <https://caddyserver.com/docs/caddyfile> |

## What it is and where it fits

Caddy is a Go web server with **automatic HTTPS** (ACME issuance and renewal, OCSP stapling) and a concise
config language. It is the edge of [`stacks/caddy-stack`](../../stacks/web-app-stack/).

**Use it when** you want TLS automation without cert-manager/certbot, or small teams/homelabs that value simplicity.
**Avoid when** you need NGINX-specific modules, very large existing NGINX estates, or xDS-driven dynamic config.

## Configuration

| File | Purpose |
|---|---|
| `configs/Caddyfile` | Production/staging: ACME, security headers snippet, zstd/gzip, body limit, active + passive health checks, JSON logs, server timeouts |
| `configs/Caddyfile.dev` | Plain HTTP `:8080`, `auto_https off`, admin API off |

Environment variables with defaults (`{$VAR:default}`) keep one file for staging and production:
`PUBLIC_HOSTNAME`, `ACME_EMAIL`, `APP_UPSTREAM`. For staging, point at the
[Let's Encrypt staging CA](https://letsencrypt.org/docs/staging-environment/) via `acme_ca` to avoid rate limits.

## Security considerations

- Persist `/data` (certificates, ACME account keys) on a volume with restricted permissions; it is sensitive.
- The admin API listens on `localhost:2019` only; never bind it to a routable address. Disable it (`admin off`) if unused.
- Caddy binds 80/443: in containers grant only `NET_BIND_SERVICE` after dropping ALL capabilities.
- `-Server` removes the `Server` header; `/metrics` returns 404 at the edge.

## Operations

- **Reload:** `caddy reload --config /etc/caddy/Caddyfile` (zero downtime; config is validated first).
- **Rollback:** revert the Caddyfile and reload; failed reloads keep the previous config running.
- **Backup:** back up the `/data` volume (certs and ACME accounts); everything else is in Git.
- **Upgrade:** bump image tag, `caddy validate`, run e2e, deploy.
- **Monitoring:** enable the `metrics` global option and scrape the admin endpoint from the internal network only.

## Troubleshooting

| Symptom | Cause |
|---|---|
| ACME challenge failures | Port 80/443 not reachable from the internet, DNS not pointing at the host, CAA records |
| `too many certificates` | Production CA rate limits - use the staging CA while testing |
| 502 from proxy | Upstream failing `health_uri`; check `reverse_proxy.health_checker` logs |

## Known limitations

- Active health checks run per Caddy instance; multiple replicas probe independently.
- Rate limiting needs a third-party module (not in the standard build).
