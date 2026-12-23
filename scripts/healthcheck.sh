#!/usr/bin/env bash
# Check a Hostwatch URL. Exit 0 if healthy, 1 if not.
set -euo pipefail

url="${1:-http://localhost:8085/healthz}"
attempts="${2:-3}"

for ((i = 1; i <= attempts; i++)); do
  code="$(curl -s -o /dev/null -m 3 -w '%{http_code}' "$url" || true)"
  if [[ "$code" == "200" ]]; then
    echo "OK $url"
    exit 0
  fi
  echo "attempt $i of $attempts: got HTTP $code from $url" >&2
  if ((i < attempts)); then sleep 2; fi
done

echo "FAILED $url" >&2
exit 1
