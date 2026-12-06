# Apache HTTP Server

| | |
|---|---|
| **Classification** | Production-oriented baseline (reverse-proxy vhost include) |
| **Supported versions** | httpd 2.4.x (image `httpd:2.4-alpine` pinned to a patch tag in tests) |
| **Validation** | `httpd -t` in the official image with the include appended to the stock `httpd.conf` |
| **Official docs** | <https://httpd.apache.org/docs/2.4/> · [Security tips](https://httpd.apache.org/docs/2.4/misc/security_tips.html) |

## Purpose

Mature, module-rich web server. Use it where `.htaccess`, mod_php/mod_wsgi legacy hosting, Shibboleth/mod_auth_*
modules, or existing Apache expertise matter. For new pure reverse-proxy deployments NGINX/Caddy/HAProxy are lighter.

## `configs/reverse-proxy.conf`

Drop-in include providing: `ServerTokens Prod`, `TraceEnable Off`, `mod_reqtimeout` slowloris protection, request size
limit, Mozilla intermediate TLS, HTTP/2, HSTS and security headers, a **closed** proxy (`ProxyRequests Off`),
`/metrics` blocked at the edge, logs to stdout/stderr for containers.

## Operations and security

- MPM: use `event` (default in the official image) for proxy workloads; size `MaxRequestWorkers` from memory per
  worker × available RAM and load-test results.
- Graceful reload: `apachectl -t && apachectl graceful`. Rollback: revert include and reload.
- Disable unused modules; every loaded module is attack surface.
- On RHEL-family hosts, SELinux requires `setsebool -P httpd_can_network_connect 1` for proxying.

## Known limitations

- The include assumes the stock image `httpd.conf` (MPM event, `Listen 80` changed to 8080 in the test harness).
