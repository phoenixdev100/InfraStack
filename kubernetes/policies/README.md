# Admission policies

Kyverno `ClusterPolicy` examples that mirror the CI security policy engine
(`scripts/pibkit/policies.py`). Apply them for defence in depth:

```bash
kubectl apply -f kubernetes/policies/kyverno-policies.yaml
```

| Policy | Enforces |
|--------|----------|
| `require-non-root` | `runAsNonRoot: true` at pod/container level |
| `require-probes-and-resources` | requests (cpu+memory), memory limit, readiness + liveness probes |
| `disallow-latest-images` | no `:latest` or untagged images |

For clusters without Kyverno, use Pod Security Admission `restricted`
(already set on the `apps` namespace) plus OPA/Gatekeeper equivalents.
