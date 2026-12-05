#!/usr/bin/env bash
# Start (default) or stop the demo stack with podman.
#   ./run.sh        build and start laya + demo app  → http://localhost:8080
#   ./run.sh down   stop and remove both containers
set -euo pipefail
cd "$(dirname "$0")"

[ -f .env ] || { echo "Missing .env (needs MUNITO_API_KEY=...)" >&2; exit 1; }

# `podman compose` delegates to Docker's compose plugin, which talks to podman's API socket.
systemctl --user start podman.socket
export DOCKER_HOST="unix://${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/podman/podman.sock"

if [ "${1:-}" = down ]; then
  podman compose down
else
  podman compose up -d --build
  echo "Demo: http://localhost:8080  (first start downloads ~650 MB of Laya weights; check: podman logs -f laya)"
fi
