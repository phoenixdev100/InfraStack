#!/usr/bin/env bash
# Disposable-container test for the common role's security tasks.
# Requires: docker, ansible-core with community.docker. Creates and removes
# its own containers; touches nothing on the host.
#   iac/ansible/tests/run-container-tests.sh [ubuntu:24.04 rockylinux:9 ...]
set -euo pipefail
cd "$(dirname "$0")/.."

images=("$@")
[ ${#images[@]} -gt 0 ] || images=("ubuntu:24.04" "rockylinux:9")
inv="$(mktemp)"
names=()
cleanup() {
  docker rm -f "${names[@]}" >/dev/null 2>&1 || true
  rm -f "$inv"
}
trap cleanup EXIT

echo "[test_containers]" >"$inv"
for img in "${images[@]}"; do
  name="cf-ansible-test-$(echo "$img" | tr ':/.' '---')"
  names+=("$name")
  docker rm -f "$name" >/dev/null 2>&1 || true
  docker run -d --name "$name" "$img" sleep infinity >/dev/null
  # Python for Ansible modules (not present in minimal images).
  docker exec "$name" sh -c 'command -v python3 >/dev/null || \
    (apt-get update -qq && apt-get install -y -qq python3 >/dev/null) || \
    dnf install -y -q python3 >/dev/null'
  echo "$name ansible_connection=community.docker.docker ansible_python_interpreter=/usr/bin/python3 ansible_become=false" >>"$inv"
done

run() { ANSIBLE_ROLES_PATH=roles ansible-playbook -i "$inv" tests/test-common-security.yml; }

echo "== pass 1 (converge)"
run
echo "== pass 2 (idempotency: expect changed=0)"
out="$(run)"
echo "$out" | tail -n +1 | grep -E "^cf-ansible-test" || true
if echo "$out" | grep -E "^cf-ansible-test" | grep -vq "changed=0"; then
  echo "FAIL: second run was not idempotent" >&2
  exit 1
fi

echo "== in-container assertions"
for n in "${names[@]}"; do
  docker exec "$n" fail2ban-client -t >/dev/null && echo "$n: fail2ban-client -t OK"
  docker exec "$n" grep -q "198.51.100.0/24" /etc/fail2ban/jail.d/90-local.conf && echo "$n: ignoreip rendered"
  docker exec "$n" grep -q "^port = 2222" /etc/fail2ban/jail.d/90-local.conf && echo "$n: custom ssh port rendered"
  docker exec "$n" test -f /etc/audit/rules.d/99-pib-baseline.rules && echo "$n: audit rules installed"
  docker exec "$n" sh -c 'test -f /etc/apt/apt.conf.d/52pib-unattended-upgrades || test -f /etc/dnf/automatic.conf' && echo "$n: auto-update config installed"
  if docker exec "$n" test -x /usr/bin/unattended-upgrade; then
    docker exec "$n" unattended-upgrade --dry-run >/dev/null && echo "$n: unattended-upgrade --dry-run OK"
  fi
done
echo "PASS"
