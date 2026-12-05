#!/usr/bin/env bash
# Build and start only the requested FireWatch service; Compose starts its required dependencies.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <auth-service|report-service|geolocation-service|media-service|notification-service|notification-worker|api-gateway|web-ui>"
  exit 2
fi
case "$1" in
  auth-service|report-service|geolocation-service|media-service|notification-service|notification-worker|api-gateway|web-ui) ;;
  *) echo "Unknown service: $1"; exit 2 ;;
esac
docker compose up -d --build "$1"
docker compose ps "$1"
