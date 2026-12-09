# lighttpd

| | |
|---|---|
| **Classification** | Reference example - not validated automatically |
| **Supported versions** | lighttpd 1.4.x (1.4.56+ for `ssl.openssl.ssl-conf-cmd` TLS settings shown) |
| **Official docs** | <https://redmine.lighttpd.net/projects/lighttpd/wiki> |

Small-footprint web server suited to embedded devices and static content on constrained hardware
(see [edge/embedded-linux](../../edge/)). For general reverse proxying prefer NGINX or Caddy.

```conf
# /etc/lighttpd/lighttpd.conf (excerpt) - validate with: lighttpd -tt -f /etc/lighttpd/lighttpd.conf
server.modules += ( "mod_openssl", "mod_proxy", "mod_setenv" )
server.port = 8080
server.tag = ""                                   # hide version
server.max-request-size = 10240                   # KiB
$SERVER["socket"] == ":8443" {
    ssl.engine  = "enable"
    ssl.pemfile = "/etc/lighttpd/tls/tls.pem"
    ssl.openssl.ssl-conf-cmd = ("MinProtocol" => "TLSv1.2", "Options" => "-SessionTicket")
}
setenv.add-response-header = ( "X-Content-Type-Options" => "nosniff", "X-Frame-Options" => "DENY" )
proxy.server = ( "" => (( "host" => "127.0.0.1", "port" => 9000 )) )
```

Validation: `lighttpd -tt -f <file>` (performs a full config test including module loading). Not wired into the
matrix because no maintained official container image exists; add a distro-package-based container test if adopted.
