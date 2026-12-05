#!/usr/bin/env bash
set -euo pipefail

SERVICE_DIR="${1:?service directory required}"
SERVICE_NAME="${2:?Consul service name required}"
DEFAULT_PORT="${3:-}"
SERVICE_DIR="$(cd "$SERVICE_DIR" && pwd)"
ROOT="$(cd "$SERVICE_DIR/../.." && pwd)"
ENV_FILE="$SERVICE_DIR/.env"
COMPOSE_FILE="$SERVICE_DIR/docker-compose.yml"
CONSUL_CONFIG_DIR="${CONSUL_CONFIG_DIR:-$ROOT/consul}"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing $ENV_FILE"
  exit 1
fi

set -a
source "$ENV_FILE"
set +a

: "${NODE_IP:?Set NODE_IP in .env}"
CONTROL_PLANE_IP="${CONTROL_PLANE_IP:-192.168.56.11}"

SERVICE_HOST_PORT="${SERVICE_HOST_PORT:-$DEFAULT_PORT}"
PROJECT="${COMPOSE_PROJECT_NAME:-$(basename "$SERVICE_DIR")}"
SERVICE_ID="${SERVICE_ID:-${SERVICE_NAME}-${NODE_IP}-${SERVICE_HOST_PORT}}"

if [[ -n "${CONSUL_CONTAINER_NAME:-}" ]]; then
  CONSUL_CONTAINER="$CONSUL_CONTAINER_NAME"
elif [[ "$NODE_IP" == "$CONTROL_PLANE_IP" ]]; then
  CONSUL_CONTAINER="$(docker ps --filter 'label=com.docker.compose.service=consul' --format '{{.Names}}' | head -n1)"
else
  CONSUL_CONTAINER="$(docker ps --filter 'label=com.docker.compose.service=consul-client' --format '{{.Names}}' | head -n1)"
fi

# Removing the service definition and reloading the agent deregisters it from Consul.
if [[ -n "$CONSUL_CONTAINER" ]] && docker inspect "$CONSUL_CONTAINER" >/dev/null 2>&1; then
  rm -f "$CONSUL_CONFIG_DIR/${SERVICE_ID}.runtime.hcl"
  docker exec "$CONSUL_CONTAINER" consul reload
else
  echo "Warning: local Consul agent not found; removing the local definition only."
  rm -f "$CONSUL_CONFIG_DIR/${SERVICE_ID}.runtime.hcl"
fi

docker compose --project-name "$PROJECT" --env-file "$ENV_FILE" -f "$COMPOSE_FILE" down
echo "Stopped $SERVICE_NAME ($SERVICE_ID)."
