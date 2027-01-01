# Packer

Golden-image templates for VM baselines. Images are built once, scanned
(trivy/inspec), and published to the catalog; hosts are then deployed from
the image - not configured ad-hoc.

## Templates

| File | Produces |
|------|----------|
| `linux-app.pkr.hcl` | Ubuntu 24.04 LTS app host (cloud-init runs Ansible baseline) |
| `windows-base.pkr.hcl` | Windows Server 2025 baseline |

## Build

```bash
packer init linux-app.pkr.hcl
packer validate linux-app.pkr.hcl
packer build -var 'subnet_id=subnet-xxx' linux-app.pkr.hcl
```

## Rules

- No secrets in templates; inject via `user_data`/`winrm` at runtime.
- AMI/image names are environment-suffixed and dated for traceability.
- Always run a vulnerability scan on the produced image before promotion.
