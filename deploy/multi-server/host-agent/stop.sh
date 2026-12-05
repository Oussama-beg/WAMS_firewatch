#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
docker compose --project-name wamsfirewatch-consul-client --env-file "$HERE/.env" -f "$HERE/docker-compose.yml" down
