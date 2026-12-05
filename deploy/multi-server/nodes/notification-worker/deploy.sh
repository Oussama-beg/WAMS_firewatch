#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ ! -f "$HERE/.env" ]]; then echo "Copy .env.example to .env and configure it first."; exit 1; fi
set -a; source "$HERE/.env"; set +a
PROJECT="${COMPOSE_PROJECT_NAME:-wamsfirewatch-notification-worker}"
docker compose --project-name "$PROJECT" --env-file "$HERE/.env" -f "$HERE/docker-compose.yml" up -d --build
