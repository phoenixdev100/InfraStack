#!/usr/bin/env bash
# Bootstrap single-node Garage: layout assign/apply, S3 key, bucket.
# Drives `garage` inside the container via `docker compose exec` (the image
# is distroless - no shell inside). Idempotent.
#   ./bootstrap.sh [bucket] [access-key]
set -euo pipefail
cd "$(dirname "$0")"

BUCKET="${1:-${GARAGE_BUCKET:-backups}}"
ACCESS_KEY="${2:-${GARAGE_ACCESS_KEY_ID:-backup-app}}"
SECRET_KEY="${GARAGE_SECRET_ACCESS_KEY:-}"

g() { docker compose exec -T garage /garage "$@"; }

echo "== waiting for garage"
for i in $(seq 1 60); do
  if g status >/dev/null 2>&1; then break; fi
  sleep 2
  [ "$i" = 60 ] && {
    echo "garage not ready" >&2
    exit 1
  }
done

echo "== layout"
NODE_ID="$(g status | awk 'NR>2 && $1 ~ /^[0-9a-f]+$/ {print $1; exit}')"
if [ -n "$NODE_ID" ] && ! g layout show | grep -q "$NODE_ID"; then
  g layout assign -z dc1 -c 1G "$NODE_ID"
  g layout apply --version 1
fi
sleep 3

echo "== key"
if [ -z "$SECRET_KEY" ]; then
  g key create "$ACCESS_KEY" | tee /tmp/garage-key.out || true
  # garage generates its own access-key ID; the name is only a label.
  KEY_ID="$(awk '/Key ID/ {print $NF; exit}' /tmp/garage-key.out)"
  SECRET_KEY="$(awk '/Secret key/ {print $NF; exit}' /tmp/garage-key.out)"
  [ -n "$KEY_ID" ] && ACCESS_KEY="$KEY_ID"
fi
[ -n "$SECRET_KEY" ] || {
  echo "could not obtain secret key" >&2
  exit 1
}

echo "== bucket"
g bucket create "$BUCKET" || true
g bucket allow --read --write --owner "$BUCKET" --key "$ACCESS_KEY" || true

cat >.s3-credentials.env <<EOF
AWS_ACCESS_KEY_ID=$ACCESS_KEY
AWS_SECRET_ACCESS_KEY=$SECRET_KEY
S3_BUCKET=$BUCKET
S3_ENDPOINT=http://localhost:${GARAGE_S3_PORT:-3900}
EOF
chmod 600 .s3-credentials.env
echo "== done: credentials in .s3-credentials.env (gitignored)"
