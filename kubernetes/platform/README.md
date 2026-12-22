# Kubernetes platform add-ons

Cluster-level resources that sit beside the workload manifests. Each file is
independent: apply only the ones whose controller you run.

| File | Purpose | Prerequisite | Verification |
|------|---------|--------------|--------------|
| `namespace-guardrails.yaml` | ResourceQuota + LimitRange for `apps`; blocks NodePort/LoadBalancer | none | runtime-verified (kind) |
| `cert-manager-issuers.yaml` | Let's Encrypt staging/prod + internal CA ClusterIssuers (backs `ingress.yaml`) | cert-manager >= 1.14 | schema-validated |
| `gateway-api.yaml` | Gateway + HTTPRoutes (HTTPS, HTTP->HTTPS redirect), Ingress alternative | Gateway API CRDs >= 1.1 + controller | schema-validated |
| `velero-schedules.yaml` | S3 BackupStorageLocation + daily/weekly backup schedules | Velero >= 1.14 + AWS plugin | schema-validated |
| `argocd-applications.yaml` | AppProject + dev/staging (auto-sync) + prod (manual) Applications | Argo CD >= 2.10 | schema-validated |

## Customize

Every value to change is marked `CHANGE_ME` or `example.com`: ACME email,
`gatewayClassName`, hostnames, bucket/`s3Url`, `repoURL`. Size the quota to
your namespace budget. Use either `gateway-api.yaml` or the base Ingress for
a host, not both.

## Validate

```bash
python scripts/pib.py run validate --only kubeconform   # strict, CRD catalog schemas
python scripts/pib.py run validate --only k8s-policy
kubectl apply --dry-run=server -f kubernetes/platform/<file>.yaml   # against your cluster
```

## Deploy and roll back

```bash
kubectl apply -f kubernetes/platform/namespace-guardrails.yaml
kubectl delete -f kubernetes/platform/namespace-guardrails.yaml     # rollback
```

Apply `cert-manager-issuers.yaml` with `letsencrypt-staging` first; switch the
Ingress annotation to `letsencrypt-prod` after a staging certificate issues.

## Limitations

Only `namespace-guardrails.yaml` was exercised on a cluster (kind v1.31:
quota accounting, LimitRange defaulting, NodePort rejection). The other files
pass strict schema validation against the controllers' CRDs but were not run
with cert-manager, a Gateway controller, Velero, or Argo CD installed.

## Prerequisites not included

- **HPA** (`components/scaling-ha/`): requires metrics-server or another
  metrics API. Without it `kubectl get hpa` shows `<unknown>` targets and
  no scaling occurs. kind quickstart:
  `kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml`
  then patch `--kubelet-insecure-tls` for kind.
- **cert-manager / Gateway API / Velero / Argo CD / Kyverno**: controllers
  must be installed separately (see each file's header comments); manifests
  here are schema-validated, controller-runtime-tested status varies -
  check `reports/` for the current maturity labels.
