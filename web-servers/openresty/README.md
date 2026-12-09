# OpenResty

| | |
|---|---|
| **Classification** | Reference example - validate with `openresty -t` before use |
| **Supported versions** | OpenResty 1.27.x (bundles NGINX core + LuaJIT) |
| **Official docs** | <https://openresty.org/en/> |

NGINX distribution with LuaJIT for programmable request handling (custom auth, dynamic routing, request
transformation). It underpins Kong and APISIX. Use it only when Lua logic at the edge is genuinely needed - the
code becomes part of your security perimeter and must be reviewed and tested like application code.

All NGINX guidance in [../nginx](../nginx/) applies (the snippets are compatible). Example: reject requests
lacking an API key header before proxying, with a constant-time comparison:

```nginx
location /api/ {
    access_by_lua_block {
        local key = ngx.var.http_x_api_key
        local expected = os.getenv("API_KEY")  -- add `env API_KEY;` in the main context
        if not key or not expected or #key ~= #expected then return ngx.exit(401) end
        local diff = 0
        for i = 1, #key do diff = bit.bor(diff, bit.bxor(key:byte(i), expected:byte(i))) end
        if diff ~= 0 then return ngx.exit(401) end
    }
    include /etc/nginx/snippets/proxy.conf;
    proxy_pass http://reference_app;
}
```

Prefer an API gateway ([api-infrastructure/gateways](../../api/)) for API key/JWT management at scale.
