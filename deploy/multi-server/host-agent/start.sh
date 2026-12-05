#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ ! -f "$HERE/.env" ]]; then echo "Copy .env.example to .env and configure it."; exit 1; fi
docker compose --project-name wamsfirewatch-consul-client --env-file "$HERE/.env" -f "$HERE/docker-compose.yml" up -d --force-recreate
echo "Consul client agent started. Local API: http://127.0.0.1:8500"
