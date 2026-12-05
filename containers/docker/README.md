# Docker daemon hardening

Validated with `dockerd --validate --config-file daemon.json` (dockerd 28.x).

`daemon.json` - deploy to `/etc/docker/daemon.json`.

Key settings:

| Setting | Why |
|---------|-----|
| `userns-remap: "default"` | Container root maps to unprivileged host UID |
| `no-new-privileges: true` | Blocks setuid escalation for all containers |
| `icc: false` | Containers cannot talk to each other unless on a user network |
| `userland-proxy: false` | Removes the docker-proxy MITM hop |
| `log-opts` | Bounded json-file logs (prevents disk fill) |

## Rootless mode (preferred for single-host)

```bash
dockerd-rootless-setuptool.sh install
systemctl --user enable docker
```

Rootless + `userns-remap` are complementary; pick one per host class.
