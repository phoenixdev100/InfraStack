# Container image & runtime hardening

## Build-time (Dockerfile)

- Multi-stage builds; final stage minimal (distroless/alpine)
- Non-root `USER` with explicit UID
- No package managers or shells in final stage where avoidable
- Pin base images by digest in production (`image@sha256:...`)
- `.dockerignore` excludes `.git`, `.env*`, tests, docs
- `HEALTHCHECK` only if the app exposes a cheap endpoint

## Runtime (compose/Kubernetes)

- `cap_drop: [ALL]` + only required `cap_add`
- `security_opt: [no-new-privileges:true]`
- `read_only: true` + `tmpfs` for `/tmp`
- `deploy.resources.limits.memory` always set
- Secrets via files/`secretKeyRef`, never env literals

## Verification

```bash
python scripts/pib.py run validate   # hadolint, compose-policy, image-pinning, k8s-policy
```
