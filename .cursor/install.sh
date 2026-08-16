#!/usr/bin/env bash
# One-time setup for the FURSA Odoo 19 environment.
# Installs Docker, configures a nested-Docker-compatible storage driver,
# pulls images, and initializes the application database with the FURSA addons.
# Idempotent: safe to run multiple times.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/.." && pwd)"
cd "$ROOT"

# 1. Install Docker engine + compose plugin if missing.
if ! command -v docker >/dev/null 2>&1; then
  echo "Installing Docker..."
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io docker-compose-v2
fi

# 2. Nested Docker cannot use the overlayfs snapshotter (whiteout extraction
#    fails), so use the vfs storage driver instead.
sudo mkdir -p /etc/docker
printf '%s\n' '{"storage-driver":"vfs","features":{"containerd-snapshotter":false}}' \
  | sudo tee /etc/docker/daemon.json >/dev/null

# 3. Start the daemon and bring up the stack (also applies networking fix).
"$DIR/start.sh"

# 4. Wait for PostgreSQL to accept connections.
echo "Waiting for PostgreSQL..."
for _ in $(seq 1 60); do
  if sudo docker compose exec -T db pg_isready -U odoo >/dev/null 2>&1; then
    echo "PostgreSQL is ready."
    break
  fi
  sleep 2
done

# 5. Initialize the application database with the FURSA addons on first run.
if sudo docker compose exec -T db psql -U odoo -d postgres -tAc \
     "SELECT 1 FROM pg_database WHERE datname='fursa'" 2>/dev/null | grep -q 1; then
  echo "Database 'fursa' already exists; skipping initialization."
else
  echo "Initializing database 'fursa' with FURSA addons..."
  sudo docker compose run --rm -T web \
    odoo -d fursa -i fursa_youth,fursa_intervention --stop-after-init --no-http
  sudo docker compose up -d
fi

echo "Install complete. Odoo (database 'fursa') is available on http://localhost:8069"
