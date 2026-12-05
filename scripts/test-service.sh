#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ $# -ne 1 ]]; then
  echo "Usage: ./scripts/test-service.sh <service-name>"
  echo "Services: auth-service report-service geolocation-service media-service notification-service api-gateway"
  exit 2
fi

case "$1" in
  auth-service|report-service|geolocation-service|media-service|notification-service|api-gateway)
    service="$1"
    ;;
  *)
    echo "Unknown service: $1"
    echo "Allowed: auth-service report-service geolocation-service media-service notification-service api-gateway"
    exit 2
    ;;
esac

echo "========== $service: Django system check =========="
docker compose exec -T "$service" python manage.py check
echo "========== $service: unit tests =========="
docker compose exec -T "$service" python manage.py test core --verbosity 2
