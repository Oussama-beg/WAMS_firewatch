#!/bin/sh
# Registers one service instance in Consul, keeps it registered, and removes it on stop.
# Inputs (env): CONSUL_HTTP_ADDR, NODE_IP, HOST_PORT. Template: /service/service.json
set -u
: "${CONSUL_HTTP_ADDR:?}" "${NODE_IP:?}" "${HOST_PORT:?}"

body=$(sed -e "s#__NODE_IP__#${NODE_IP}#g" -e "s#__HOST_PORT__#${HOST_PORT}#g" /service/service.json)
id=$(printf '%s\n' "$body" | sed -n 's/^ *"ID": *"\([^"]*\)".*/\1/p' | head -n 1)

register() {
  printf '%s' "$body" | curl -fsS -X PUT --data-binary @- "$CONSUL_HTTP_ADDR/v1/agent/service/register" >/dev/null
}

cleanup() {
  echo "deregistering $id"
  curl -fsS -X PUT "$CONSUL_HTTP_ADDR/v1/agent/service/deregister/$id" >/dev/null || true
  exit 0
}
trap cleanup TERM INT

until register; do
  echo "Consul not reachable at $CONSUL_HTTP_ADDR, retrying in 5s"
  sleep 5 & wait $!
done
echo "registered $id"

# Re-register only if Consul lost the service (for example after a Consul restart).
while true; do
  sleep 30 & wait $!
  if ! curl -fsS "$CONSUL_HTTP_ADDR/v1/agent/service/$id" >/dev/null 2>&1; then
    register && echo "re-registered $id"
  fi
done
