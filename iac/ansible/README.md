# Ansible

Baseline configuration management for Linux and Windows hosts.

## Layout

| Path | Purpose |
|------|---------|
| `playbooks/site.yml` | Entry point: imports os-specific plays |
| `playbooks/hardening-linux.yml` | CIS-aligned Linux baseline |
| `playbooks/hardening-windows.yml` | Windows baseline (win_* modules) |
| `roles/common/` | Shared tasks (users, ssh, updates, fail2ban, auto-updates, auditd) |
| `roles/docker_ce/` | Docker Engine install + daemon hardening |
| `inventory/hosts.ini` | Example static inventory |
| `group_vars/` | Per-group variables (vault-encrypted where sensitive) |

## Usage

```bash
ansible-playbook -i inventory/hosts.ini playbooks/site.yml --check --diff
ansible-lint -c .ansible-lint .
```

## Rules

- No secrets in plain text: use `ansible-vault` or external vars at runtime.
- Idempotent tasks only; `changed_when`/`failed_when` where commands aren't.
- Production profile lint must pass before merge.

## Security tasks (roles/common/tasks/security.yml)

fail2ban, unattended-upgrades (Debian) / dnf-automatic (RHEL), auditd.
Configs come from `linux/`; toggle via `common_*` vars (see role defaults).
Legacy `pib_*` names still work. `pib_ssh_port` now actually sets sshd Port
and the UFW allow rule (previously a dead variable).

## Container tests

`tests/run-container-tests.sh` runs the security tasks against disposable
ubuntu/rockylinux containers twice (converge + idempotency) - verified PASS.
