# Static asset hosting

Serve via the same nginx/caddy configs in `web-servers/` - add a `location` block for `/static/` or `/assets/` with:

- `root /usr/share/nginx/html` (or equivalent)
- `try_files $uri $uri/ =404`
- Gzip/brotli precompressed assets
- `Cache-Control` per asset type

SPA fallback: `try_files $uri $uri/ /index.html` ONLY for the app shell, never for `/api/`.
