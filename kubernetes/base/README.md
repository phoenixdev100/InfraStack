# Base manifests

Environment-agnostic K8s manifests: namespace (PSA restricted), reference-app
deployment, postgres StatefulSet, redis, network policies, ingress, PDB.
Overlays in `../kustomize/<env>/`.
