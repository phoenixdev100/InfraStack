# API infrastructure

| File | Purpose |
|------|---------|
| `openapi.yaml` | OpenAPI 3.1 spec for the reference app |
| `rate-limit-patterns.md` | Gateway/app-level rate limiting patterns |

The reference app implements this contract; Kong/NGINX/Envoy gateway
configs terminate TLS and enforce authn/rate limits at the edge.
