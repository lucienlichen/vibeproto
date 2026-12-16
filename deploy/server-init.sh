#!/bin/bash
# Run once on a fresh Ubuntu 22.04 server as root or sudo user

set -e

echo "=== Installing Docker ==="
apt-get update -q
apt-get install -y ca-certificates curl gnupg python3
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -q
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

if [ -n "${DEPLOY_ROOT:-}" ] && [ -n "${STORAGE_ROOT:-}" ]; then
  sudo install -d -o "$USER" -g "$USER" -- "$DEPLOY_ROOT" "$STORAGE_ROOT"
else
  echo "Create the configured DEPLOY_ROOT and STORAGE_ROOT directories before deployment."
fi

echo "=== Host prepared ==="
echo "Provision deploy/.env and deploy/docker-compose.override.yml privately."
echo "Follow docs/更新与部署工作流.md and run python3 deploy/release.py before release."
