#!/usr/bin/env bash
# Start/stop any single stack on this VM.
#   ./wams.sh <stack> <up|down|ps|logs> [instance]
# stacks: consul traefik postgres rabbitmq auth report geolocation media notification gateway web-ui
# instance (2, 3, ...) starts an extra copy of the same service with its own project name and
# host port, so several instances (for example two report services) can run on one VM or on
# different VMs and Traefik load balances them.
set -euo pipefail
cd "$(dirname "$0")"

stack="${1:?usage: $0 <stack> <up|down|ps|logs> [instance]}"
action="${2:-up}"
instance="${3:-1}"
[ -f "$stack/docker-compose.yml" ] || { echo "unknown stack: $stack" >&2; exit 1; }
[ -f .env ] || { echo "missing .env (copy .env.example)" >&2; exit 1; }

declare -A base=([auth]=18111 [report]=18112 [geolocation]=18113 [media]=18114 [notification]=18115 [gateway]=18000 [web-ui]=18001)
project="wams-$stack"
if [ -n "${base[$stack]:-}" ]; then
  # Instance N listens on base + 10*(N-1) unless HOST_PORT is already set.
  export HOST_PORT="${HOST_PORT:-$(( ${base[$stack]} + 10 * (instance - 1) ))}"
  [ "$instance" -gt 1 ] && project="$project-$instance"
  # Only the first instance runs the database migrations.
  [ "$instance" -gt 1 ] && export RUN_MIGRATIONS=false
fi

cmd=(docker compose -p "$project" --env-file .env -f "$stack/docker-compose.yml")
case "$action" in
  up)   "${cmd[@]}" up -d --build ;;
  down) "${cmd[@]}" down ;;
  ps)   "${cmd[@]}" ps ;;
  logs) "${cmd[@]}" logs -f --tail=100 ;;
  *) echo "action must be up, down, ps or logs" >&2; exit 1 ;;
esac
