# WAF

`owasp-crs-baseline.yaml` - OWASP Core Rule Set paranoia-level baseline.

Deploy via Cloudflare/AWS WAF/Azure Front Door or ModSecurity+CRS on the
origin. Always run WAF in count mode first, tune false positives, then
enforce.

## Rules

- Block: SQLi, XSS, path traversal, protocol attacks (paranoia 1-2)
- Log: everything else initially; promote to block after tuning
- Exclusions only with documented justification + expiry
