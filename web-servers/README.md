# Web Servers & Reverse Proxies

Edge and reverse-proxy configurations sharing one security baseline: TLS 1.2+ (Mozilla intermediate),
HSTS and security headers, request size/time limits, rate limiting, upstream health checks, JSON access logs,
`/metrics` blocked at the edge, unprivileged containers.

| Technology | Status | Validation | Best for |
|---|---|---|---|
| [NGINX](nginx/) | implemented | `nginx -t` (Docker), e2e stack | General reverse proxy, static content |
| [Caddy](caddy/) | implemented | `caddy validate` + `caddy fmt` (runs locally) | Automatic HTTPS, simplicity |
| [HAProxy](haproxy/) | implemented | `haproxy -c` (Docker) | High-scale L4/L7 load balancing, stick tables |
| [Traefik](traefik/) | implemented | YAML + container startup check (Docker) | Dynamic discovery (Docker/K8s labels, CRDs) |
| [Envoy](envoy/) | implemented | `envoy --mode validate` (Docker) | Advanced L7, xDS, service mesh data plane |
| [Apache httpd](apache/) | implemented | `httpd -t` (Docker) | Module ecosystem, legacy hosting |
| [OpenResty](openresty/) | reference | - | Lua-programmable edge |
| [lighttpd](lighttpd/) | reference | - | Embedded / constrained hosts |
| [IIS](iis/) | reference | PowerShell parse (windows/iis) | Windows/.NET hosting |

Choosing: see [docs/architecture/edge-proxy-comparison.md](../README.md).
