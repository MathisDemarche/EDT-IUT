#!/usr/bin/env bash
set -Eeuo pipefail

# Deploy a specific Git revision (or origin/main) and automatically restore the
# current revision if the health check fails. Re-exec after checkout so the new
# revision's deployment steps, rather than a stale in-memory script, are used.
APP_DIR=/opt/satellys
BACKUP_ROOT=/var/backups/satellys
SERVICE_NAME=satellys
CURRENT_COMMIT=""
TARGET_COMMIT=""
BACKUP_DIR=""
CONTINUE_DEPLOY=false

if [[ ${1:-} == "--continue-deploy" ]]; then
  CURRENT_COMMIT=${2:?Missing previous revision}
  TARGET_COMMIT=${3:?Missing target revision}
  BACKUP_DIR=${4:?Missing backup directory}
  CONTINUE_DEPLOY=true
else
  TARGET_REF=${1:-origin/main}
fi

if [[ ${EUID} -ne 0 ]]; then
  echo "Run with sudo." >&2
  exit 1
fi

cd "$APP_DIR"
git rev-parse --is-inside-work-tree >/dev/null

rollback() {
  if [[ -z "$CURRENT_COMMIT" ]]; then
    return
  fi
  echo "Deployment failed; restoring ${CURRENT_COMMIT}." >&2
  git checkout --detach --force "$CURRENT_COMMIT"
  "$APP_DIR/.venv/bin/python" -m pip install --disable-pip-version-check -r requirements.txt
  systemctl restart "$SERVICE_NAME"
}
trap rollback ERR

if [[ "$CONTINUE_DEPLOY" == true ]]; then
  if [[ "$(git rev-parse HEAD)" != "$TARGET_COMMIT" ]]; then
    echo "Deployment continuation does not match the checked-out revision." >&2
    false
  fi
else
  if [[ -n $(git status --porcelain) ]]; then
    echo "Deployment cancelled: the server checkout contains local changes." >&2
    exit 1
  fi

  git fetch --prune origin
  TARGET_COMMIT=$(git rev-parse --verify "${TARGET_REF}^{commit}")
  CURRENT_COMMIT=$(git rev-parse HEAD)

  if [[ "$TARGET_COMMIT" == "$CURRENT_COMMIT" ]]; then
    echo "Satellys is already on ${CURRENT_COMMIT}."
    exit 0
  fi

  STAMP=$(date -u +%Y%m%dT%H%M%SZ)
  BACKUP_DIR="$BACKUP_ROOT/$STAMP-$CURRENT_COMMIT"
  install -d -m 0700 "$BACKUP_DIR"
  printf '%s\n' "$CURRENT_COMMIT" > "$BACKUP_DIR/git-revision.txt"
  cp -a /etc/nginx/sites-available/satellys "$BACKUP_DIR/nginx-satellys.conf" 2>/dev/null || true
  cp -a /etc/systemd/system/satellys.service "$BACKUP_DIR/satellys.service" 2>/dev/null || true
  if [[ -d /var/lib/satellys ]]; then
    tar -C /var/lib -czf "$BACKUP_DIR/satellys-state.tar.gz" satellys
    chmod 0600 "$BACKUP_DIR/satellys-state.tar.gz"
  fi

  git checkout --detach --force "$TARGET_COMMIT"
  exec "$APP_DIR/deploy/azure/deploy.sh" --continue-deploy "$CURRENT_COMMIT" "$TARGET_COMMIT" "$BACKUP_DIR"
fi

"$APP_DIR/.venv/bin/python" -m pip install --disable-pip-version-check -r requirements.txt
"$APP_DIR/.venv/bin/python" -m py_compile app/backend/proxy.py
install -D -m 0644 deploy/azure/satellys.service /etc/systemd/system/satellys.service
systemctl daemon-reload
systemctl restart "$SERVICE_NAME"
healthy=false
for _ in $(seq 1 15); do
  if curl --fail --silent --show-error http://127.0.0.1:8000/api/health >/dev/null; then
    healthy=true
    break
  fi
  sleep 1
done
if [[ "$healthy" != true ]]; then
  false
fi
trap - ERR

printf '%s\n' "$TARGET_COMMIT" > "$BACKUP_ROOT/current-git-revision.txt"
echo "Satellys deployed successfully: ${TARGET_COMMIT}"
