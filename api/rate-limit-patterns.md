# Rate limiting patterns

## Edge (preferred)

Terminate at the reverse proxy/gateway so abusive traffic never reaches
app instances:

- NGINX: `limit_req_zone` + `limit_req` (see web-servers/nginx snippets)
- Envoy: `local_rate_limit` / `global_rate_limit` filter
- Kong: rate-limiting plugin per consumer/service

## Application-level

Token bucket per client/IP; return `429` + `Retry-After`. The reference
app exposes request counts via `/metrics` for tuning limits from data.

## Guidelines

- Separate limits for anonymous vs authenticated callers.
- Log rate-limit hits at `info`; alert on sustained saturation.
- Never rate-limit health probes (`/healthz`, `/readyz`) - they must stay cheap.
