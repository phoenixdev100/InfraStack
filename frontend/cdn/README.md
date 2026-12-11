# CDN / edge caching

`cache-rules.yaml` - provider-agnostic cache rule examples (Cloudflare-style
concepts; adapt to CloudFront/Fastly/Cloudflare).

## Rules

- Hashed assets (`/assets/*.[a-f0-9]{8,}.*`): cache 1y immutable
- HTML: `no-cache` (always revalidate)
- API responses: `private, no-store` unless explicitly cacheable
- Authenticated content: bypass cache entirely
