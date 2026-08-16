#!/usr/bin/env bash
# Per-boot startup for the FURSA Odoo 19 environment.
# Starts the Docker daemon (this VM has no systemd), applies the networking
# fix required for nested Docker, and brings up the docker-compose stack.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

docker_responds() {
  # Bounded probe so a stale socket can never make us hang.
  sudo timeout 5 docker version >/dev/null 2>&1
}

start_docker_daemon() {
  if docker_responds; then
    echo "Docker daemon already running."
    return 0
  fi

  # Remove stale socket/pid left behind by a previously stopped daemon.
  sudo rm -f /var/run/docker.pid /var/run/docker.sock 2>/dev/null || true

  echo "Starting Docker daemon..."
  # Open the log with the current (unprivileged) shell so the redirect never
  # depends on the elevated shell's permissions, then let the detached, root
  # daemon inherit those file descriptors. setsid keeps it alive independently
  # of this script's session.
  local log="${DOCKERD_LOG:-$HOME/.fursa-dockerd.log}"
  sudo setsid dockerd >"$log" 2>&1 </dev/null &

  for _ in $(seq 1 60); do
    if docker_responds; then
      echo "Docker daemon is up."
      return 0
    fi
    sleep 1
  done

  echo "ERROR: Docker daemon failed to start. Last log lines:" >&2
  tail -n 40 "${DOCKERD_LOG:-$HOME/.fursa-dockerd.log}" >&2 || true
  return 1
}

fix_nested_networking() {
  # Inside a nested container, bridged container-to-container traffic is passed
  # through the host netfilter chains and dropped. Letting it bypass netfilter
  # restores connectivity between the web and db containers.
  sudo sysctl -w net.bridge.bridge-nf-call-iptables=0 >/dev/null 2>&1 || true
  sudo sysctl -w net.bridge.bridge-nf-call-ip6tables=0 >/dev/null 2>&1 || true
  sudo iptables -P FORWARD ACCEPT 2>/dev/null || true
}

start_docker_daemon
fix_nested_networking

# Odoo compose bind-mounts ../enterprise (optional Odoo Enterprise addons).
sudo mkdir -p /enterprise

echo "Bringing up docker-compose stack..."
sudo docker compose up -d

echo "FURSA environment is starting. Odoo will be available on http://localhost:8069"
