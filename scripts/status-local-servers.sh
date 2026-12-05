#!/usr/bin/env bash
# Show the simulated server containers and their assigned Docker LAN addresses.
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose -f docker-compose.yml -f docker-compose.local-servers.yml ps
printf '\nContainer IP addresses:\n'
for service in postgres rabbitmq consul traefik auth-service report-service geolocation-service media-service notification-service notification-worker api-gateway web-ui; do
  id=$(docker compose -f docker-compose.yml -f docker-compose.local-servers.yml ps -q "$service" 2>/dev/null || true)
  if [[ -n "$id" ]]; then
    docker inspect -f '{{.Name}}  {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$id"
  fi
done
