# Kubernetes

Hardened Kubernetes manifests for the reference platform.

## Layout

| Path | Purpose |
|------|---------|
| `base/` | Environment-agnostic manifests (Namespace, ServiceAccount, workloads) |
| `kustomize/<env>/` | Per-environment Kustomize overlays (patches, replicas, ingress host) |
| `helm/charts/reference-app/` | Helm chart packaging the same workload |
| `policies/` | Admission-time policy examples (Kyverno / Pod Security) |

## Security baseline

Every workload manifest satisfies the repository policy engine
(`scripts/pibkit/policies.py`) and is expected to also pass cluster admission:

- `automountServiceAccountToken: false` unless the API is required
- `runAsNonRoot`, `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`
- `readOnlyRootFilesystem: true` with explicit `emptyDir`/`persistentVolumeClaim` mounts
- `seccompProfile.type: RuntimeDefault`
- `resources.requests` (cpu+memory) and `resources.limits.memory`
- `readinessProbe` + `livenessProbe` on long-running containers
- Images pinned to explicit tags (never `latest`)
- No inline secret values - use `secretKeyRef`, External Secrets, or SOPS

## Validation

```bash
python scripts/pib.py run validate   # kubeconform (K8s 1.34 + 1.36) + policy
python scripts/pib.py run unit       # rendered-output tests where applicable
```

Rendered Kustomize/Helm output is written to `reports/generated/rendered/`
for audit. In a cluster, enforce the same rules with the Kyverno policies in
`policies/` or Pod Security Admission `restricted`.
