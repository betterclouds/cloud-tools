#!/usr/bin/env bash
# Installs and starts Hello Cloud on an Amazon Linux (2 or 2023) EC2 instance.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/betterclouds/cloud-tools/main/hello-cloud/deploy/install.sh | bash
#
# Re-running this script is safe: it pulls the latest code and restarts the service.
set -euo pipefail

REPO_URL="https://github.com/betterclouds/cloud-tools.git"
INSTALL_DIR="/opt/cloud-tools"
APP_DIR="$INSTALL_DIR/hello-cloud"
APP_USER="ec2-user"

echo "==> Installing system dependencies (python3, git)"
sudo yum install -y python3 python3-pip git

echo "==> Setting up $INSTALL_DIR"
sudo mkdir -p "$INSTALL_DIR"
sudo chown "$APP_USER:$APP_USER" "$INSTALL_DIR"

echo "==> Cloning/updating cloud-tools repo"
if [ -d "$INSTALL_DIR/.git" ]; then
  sudo -u "$APP_USER" git -C "$INSTALL_DIR" pull
else
  sudo -u "$APP_USER" git clone "$REPO_URL" "$INSTALL_DIR"
fi

echo "==> Creating virtualenv and installing dependencies"
sudo -u "$APP_USER" python3 -m venv "$APP_DIR/venv"
sudo -u "$APP_USER" "$APP_DIR/venv/bin/pip" install --upgrade pip
sudo -u "$APP_USER" "$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt" gunicorn

echo "==> Installing systemd service"
sudo cp "$APP_DIR/deploy/hello-cloud.service" /etc/systemd/system/hello-cloud.service
sudo systemctl daemon-reload
sudo systemctl enable hello-cloud
sudo systemctl restart hello-cloud

echo
echo "==> Done. Hello Cloud is running on port 8080."
echo "    Status: sudo systemctl status hello-cloud"
echo "    Logs:   sudo journalctl -u hello-cloud -f"
echo "    Don't forget to open port 8080 (or your ALB target port) in the instance's security group."
