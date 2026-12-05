#!/usr/bin/env bash
set -euo pipefail

SERVICE_DIR="${1:?service directory required}"
SERVICE_NAME="${2:?Consul service name required}"
DEFAULT_PORT="${3:?default host port required}"
HEALTH_PATH="${4:?health path required}"

SERVICE_DIR="$(cd "$SERVICE_DIR" && pwd)"
ROOT="$(cd "$SERVICE_DIR/../.." && pwd)"
ENV_FILE="$SERVICE_DIR/.env"
COMPOSE_FILE="$SERVICE_DIR/docker-compose.yml"
TEMPLATE_FILE="$SERVICE_DIR/consul-service.hcl"
CONSUL_CONFIG_DIR="${CONSUL_CONFIG_DIR:-$ROOT/consul}"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing $ENV_FILE. Copy .env.example to .env and configure it first."
  exit 1
fi
if [[ ! -f "$TEMPLATE_FILE" ]]; then
  echo "Missing Consul service template: $TEMPLATE_FILE"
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

if [[ ! "$SERVICE_ID" =~ ^[A-Za-z0-9._-]+$ ]]; then
  echo "SERVICE_ID may contain only letters, numbers, dots, underscores, and hyphens."
  exit 1
fi

# Find the one Consul agent that belongs to this Docker host.
if [[ -n "${CONSUL_CONTAINER_NAME:-}" ]]; then
  CONSUL_CONTAINER="$CONSUL_CONTAINER_NAME"
elif [[ "$NODE_IP" == "$CONTROL_PLANE_IP" ]]; then
  CONSUL_CONTAINER="$(docker ps --filter 'label=com.docker.compose.service=consul' --format '{{.Names}}' | head -n1)"
else
  CONSUL_CONTAINER="$(docker ps --filter 'label=com.docker.compose.service=consul-client' --format '{{.Names}}' | head -n1)"
fi

if [[ -z "$CONSUL_CONTAINER" ]] || ! docker inspect "$CONSUL_CONTAINER" >/dev/null 2>&1; then
  echo "Could not find the local Consul agent container."
  if [[ "$NODE_IP" == "$CONTROL_PLANE_IP" ]]; then
    echo "Start the control plane first. Expected its Consul server agent on this host."
  else
    echo "Start host-agent/start.sh on this VM first."
  fi
  exit 1
fi

if [[ "$(docker inspect -f '{{.State.Running}}' "$CONSUL_CONTAINER")" != "true" ]]; then
  echo "Consul agent container $CONSUL_CONTAINER is not running."
  exit 1
fi

mkdir -p "$CONSUL_CONFIG_DIR"

# Build and start the application first. The service is not added to Consul until healthy.
docker compose --project-name "$PROJECT" --env-file "$ENV_FILE" -f "$COMPOSE_FILE" up -d --build --remove-orphans

HEALTH_URL="http://${NODE_IP}:${SERVICE_HOST_PORT}${HEALTH_PATH}"
echo "Waiting for service health: $HEALTH_URL"
healthy=0
for attempt in $(seq 1 60); do
  if curl --silent --show-error --fail --max-time 3 "$HEALTH_URL" >/dev/null 2>&1; then
    healthy=1
    break
  fi
  sleep 2
done

if [[ "$healthy" -ne 1 ]]; then
  echo "Service did not become healthy; its Consul definition was not installed."
  docker compose --project-name "$PROJECT" --env-file "$ENV_FILE" -f "$COMPOSE_FILE" ps
  exit 1
fi

# Consul's local agent loads this HCL service definition from its config directory.
# A reload makes the agent register it with the Consul catalog and begin its health check.
TMP_FILE="$CONSUL_CONFIG_DIR/.${SERVICE_ID}.runtime.hcl.tmp"
FINAL_FILE="$CONSUL_CONFIG_DIR/${SERVICE_ID}.runtime.hcl"
SERVICE_NAME="$SERVICE_NAME" SERVICE_ID="$SERVICE_ID" NODE_IP="$NODE_IP" \
SERVICE_HOST_PORT="$SERVICE_HOST_PORT" HEALTH_PATH="$HEALTH_PATH" \
python3 - "$TEMPLATE_FILE" "$TMP_FILE" <<'PY'
import os, pathlib, sys
template = pathlib.Path(sys.argv[1]).read_text()
replacements = {
    "__SERVICE_ID__": os.environ["SERVICE_ID"],
    "__NODE_IP__": os.environ["NODE_IP"],
    "__SERVICE_HOST_PORT__": os.environ["SERVICE_HOST_PORT"],
    "__HEALTH_PATH__": os.environ["HEALTH_PATH"],
}
for key, value in replacements.items():
    template = template.replace(key, value)
import re
if re.search(r"__[A-Z0-9_]+__", template):
    raise SystemExit("Unresolved placeholder remains in Consul service template.")
pathlib.Path(sys.argv[2]).write_text(template)
PY
mv "$TMP_FILE" "$FINAL_FILE"

if ! docker exec "$CONSUL_CONTAINER" consul reload; then
  rm -f "$FINAL_FILE"
  docker exec "$CONSUL_CONTAINER" consul reload >/dev/null 2>&1 || true
  echo "Consul rejected the service configuration. Check the HCL template."
  exit 1
fi

if [[ "$NODE_IP" == "$CONTROL_PLANE_IP" ]]; then
  CONSUL_LOCAL_HTTP="${CONSUL_LOCAL_HTTP:-http://127.0.0.1:18500}"
else
  CONSUL_LOCAL_HTTP="${CONSUL_LOCAL_HTTP:-http://127.0.0.1:8500}"
fi

echo "Waiting for the local Consul agent to load instance $SERVICE_ID..."
discovered=0
for attempt in $(seq 1 30); do
  if curl --silent --show-error --fail --max-time 3 "$CONSUL_LOCAL_HTTP/v1/agent/services" 2>/dev/null |
      SERVICE_ID="$SERVICE_ID" python3 -c 'import json,os,sys; data=json.load(sys.stdin); sys.exit(0 if os.environ["SERVICE_ID"] in data else 1)' 2>/dev/null; then
    discovered=1
    break
  fi
  sleep 2
done

if [[ "$discovered" -ne 1 ]]; then
  echo "The service is running, but the local Consul agent has not loaded its definition."
  echo "Check the Consul agent logs: docker logs $CONSUL_CONTAINER"
  exit 1
fi

echo "Consul agent loaded $SERVICE_NAME ($SERVICE_ID) at $NODE_IP:$SERVICE_HOST_PORT."

echo "Waiting for VM-A's Consul catalog to see the instance..."
catalog_url="http://${CONTROL_PLANE_IP}:18500/v1/health/service/${SERVICE_NAME}?passing"
catalog_seen=0
for attempt in $(seq 1 30); do
  if curl --silent --show-error --fail --max-time 3 "$catalog_url" 2>/dev/null |
      SERVICE_ID="$SERVICE_ID" python3 -c 'import json,os,sys; rows=json.load(sys.stdin); sys.exit(0 if any(row.get("Service",{}).get("ID")==os.environ["SERVICE_ID"] for row in rows) else 1)' 2>/dev/null; then
    catalog_seen=1
    break
  fi
  sleep 2
done

if [[ "$catalog_seen" -ne 1 ]]; then
  echo "The local agent loaded the service, but VM-A's Consul catalog has not received it yet."
  echo "Check Consul gossip connectivity and the service's health check."
  exit 1
fi

echo "Consul catalog discovered $SERVICE_NAME ($SERVICE_ID). Traefik refreshes from that catalog automatically."
echo "Traefik will refresh its Consul Catalog view automatically."
