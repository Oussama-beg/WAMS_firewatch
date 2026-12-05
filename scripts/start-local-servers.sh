#!/usr/bin/env bash
# Start FireWatch as separate Dockerized server nodes on one local Docker LAN.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then
  echo "Missing .env. Copy .env.example to .env and configure your secrets/email first." >&2
  exit 1
fi
docker compose -f docker-compose.yml -f docker-compose.local-servers.yml up -d --build
