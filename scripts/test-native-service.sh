#!/usr/bin/env bash
# Run Django checks and tests for one service using its independent native venv.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
SERVICE="${1:-}"
case "$SERVICE" in
  auth-service) DIR=auth_service; DB=wamsfirewatch_auth ;;
  report-service) DIR=report_service; DB=wamsfirewatch_reports ;;
  geolocation-service) DIR=geolocation_service; DB=wamsfirewatch_geo ;;
  media-service) DIR=media_service; DB=wamsfirewatch_media ;;
  notification-service) DIR=notification_service; DB=wamsfirewatch_notifications ;;
  api-gateway) DIR=api_gateway; DB= ;;
  *) echo "Usage: $0 <auth-service|report-service|geolocation-service|media-service|notification-service|api-gateway>" >&2; exit 2 ;;
esac
if [[ -f .env.native ]]; then set -a; source .env.native; set +a; fi
source "$ROOT/$DIR/.venv/bin/activate"
export DB_HOST="${DB_HOST:-127.0.0.1}" DB_USER="${DB_USER:-wamsfirewatch}" DB_PASSWORD="${DB_PASSWORD:-wamsfirewatch_dev_password}" DB_NAME="${DB_NAME:-$DB}"
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-wamsfirewatch-local-development-key-change-me}"
export INTERNAL_SERVICE_TOKEN="${INTERNAL_SERVICE_TOKEN:-wamsfirewatch-local-internal-token}"
cd "$ROOT/$DIR"
python manage.py check
python manage.py test core --verbosity 2
