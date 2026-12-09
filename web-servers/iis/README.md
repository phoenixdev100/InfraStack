# Internet Information Services (IIS)

| | |
|---|---|
| **Classification** | Reference example - validate on Windows Server with `appcmd` / IIS Manager |
| **Supported versions** | IIS 10 (Windows Server 2019/2022/2025) |
| **Official docs** | <https://learn.microsoft.com/iis/> |

Windows web server for ASP.NET / .NET applications. Hardening automation lives in
[windows/iis](../../windows/) (PowerShell, parse-validated in CI). Key production settings:

| Setting | Recommendation |
|---|---|
| TLS | Disable SSL 3.0/TLS 1.0/1.1 via SCHANNEL registry (see `windows/windows-security`), enable TLS 1.2/1.3 |
| Headers | Remove `X-Powered-By`, set `removeServerHeader="true"` in `requestFiltering` |
| Request filtering | `maxAllowedContentLength`, deny double escaping, block unlisted verbs |
| App pools | One pool per app, `ApplicationPoolIdentity`, no LocalSystem |
| Logging | W3C extended logs with `X-Forwarded-For`, shipped to the central log platform |
| Reverse proxy | ARR + URL Rewrite; prefer a Linux edge proxy or Azure Application Gateway when possible |

```xml
<!-- web.config excerpt: security headers and request limits -->
<system.webServer>
  <security>
    <requestFiltering removeServerHeader="true" allowDoubleEscaping="false">
      <requestLimits maxAllowedContentLength="10485760" />
    </requestFiltering>
  </security>
  <httpProtocol>
    <customHeaders>
      <remove name="X-Powered-By" />
      <add name="X-Content-Type-Options" value="nosniff" />
      <add name="Strict-Transport-Security" value="max-age=63072000; includeSubDomains" />
    </customHeaders>
  </httpProtocol>
</system.webServer>
```
