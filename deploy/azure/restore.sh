#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: sudo /opt/satellys/deploy/azure/restore.sh <git-revision>" >&2
  echo "Available versions: git -C /opt/satellys log --oneline --all" >&2
  exit 1
fi

exec /opt/satellys/deploy/azure/deploy.sh "$1"
