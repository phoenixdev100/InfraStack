# Terraform (IaC)

Modular Terraform for the reference platform. State backends are configured
per environment in `envs/<env>/backend.tf` (S3 + DynamoDB lock in real deploys;
local state is for development only).

## Layout

| Path | Purpose |
|------|---------|
| `modules/network/` | VPC, subnets, route tables, security groups |
| `modules/compute/` | VM/container host baseline (cloud-agnostic shape) |
| `envs/<env>` | Environment roots wiring modules together |

## Validation (CI)

```bash
terraform fmt -check -recursive
terraform -chdir=envs/dev init -backend=false && terraform -chdir=envs/dev validate
terraform -chdir=envs/dev test        # mock_provider tests, no cloud needed
```

TFLint runs with the AWS ruleset (`.tflint.hcl`). All provider versions are
pinned; `renovate.json` tracks updates.

## Rules

- No secrets in `.tf`/`.tfvars` - use env vars or a secrets manager data source.
- Every module exposes `outputs` for composition; environments never hardcode
  module internals.
- `terraform test` must pass before merge; tests use `mock_provider`.
