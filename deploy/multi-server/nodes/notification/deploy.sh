#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
exec "$ROOT/scripts/deploy-service.sh" "$HERE" "wamsfirewatch-notification-service" "18115" "/health"
