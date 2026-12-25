#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077

if [[ -e secrets.yaml || -L secrets.yaml ]]; then
  echo "Refusing to overwrite esphome/secrets.yaml" >&2
  exit 1
fi

# Keep the age identity in the pipe and publish only a complete, verified file.
tmp=$(mktemp .secrets.yaml.XXXXXXXX)
trap 'rm -f "$tmp"' EXIT
op read 'op://Employee/Home Assistant ESPHome age key/password' |
  SOPS_AGE_KEY_FILE=/dev/stdin sops decrypt secrets.enc.yaml > "$tmp"
test -s "$tmp"
ln "$tmp" secrets.yaml
