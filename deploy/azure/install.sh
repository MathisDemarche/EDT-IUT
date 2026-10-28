#!/usr/bin/env bash
set -euo pipefail

APP_DIR=/opt/satellys
SERVICE_USER=satellys

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this installer with sudo." >&2
  exit 1
fi

if [[ ! -f "${APP_DIR}/requirements.txt" || ! -f "${APP_DIR}/app/backend/proxy.py" ]]; then
  echo "Clone the Satellys repository to ${APP_DIR} before running this installer." >&2
  exit 1
fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "This installer expects Ubuntu or another apt-based Linux distribution." >&2
  exit 1
fi

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-venv ca-certificates curl git

if ! id -u "${SERVICE_USER}" >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/satellys --create-home --shell /usr/sbin/nologin "${SERVICE_USER}"
fi

python3 -m venv "${APP_DIR}/.venv"
"${APP_DIR}/.venv/bin/python" -m pip install --upgrade pip
"${APP_DIR}/.venv/bin/python" -m pip install -r "${APP_DIR}/requirements.txt"

DEPLOY_USER=$(stat -c '%U' "${APP_DIR}")
chown -R "${DEPLOY_USER}:${SERVICE_USER}" "${APP_DIR}"
chmod -R o-rwx "${APP_DIR}"
find "${APP_DIR}" -type d -exec chmod g+rx,g+s {} +
find "${APP_DIR}" -type f -exec chmod g+r {} +
install -D -m 0644 "${APP_DIR}/deploy/azure/satellys.service" /etc/systemd/system/satellys.service
chmod 0750 "${APP_DIR}/deploy/azure/deploy.sh" "${APP_DIR}/deploy/azure/restore.sh"
systemctl daemon-reload
systemctl enable --now satellys.service

echo "Satellys is listening on 127.0.0.1:8000. Next, install and sign in to Tailscale, then run: sudo tailscale serve --bg 8000"
