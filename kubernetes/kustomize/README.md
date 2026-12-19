# Kustomize overlays

`development/`, `staging/`, `production/` - per-environment overlays
patching replicas and image tags over `kubernetes/base`. Rendered output
is kubeconform-validated + policy-checked in CI.
