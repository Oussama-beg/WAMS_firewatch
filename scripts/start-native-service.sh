#!/usr/bin/env bash
# Run one WAMS microservice directly on the host (no Docker).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
SERVICE="${1:-}"
if [[ -z "$SERVICE" ]]; then
  echo "Usage: $0 <auth-service|report-service|geolocation-service|media-service|notification-service|notification-worker|api-gateway|web-ui>" >&2
  exit 2
fi
if [[ -f .env.native ]]; then set -a; source .env.native; set +a; fi
export DB_HOST="${DB_HOST:-127.0.0.1}"
export DB_USER="${DB_USER:-wamsfirewatch}"
export DB_PASSWORD="${DB_PASSWORD:-wamsfirewatch_dev_password}"
export POSTGRES_USER="$DB_USER" POSTGRES_PASSWORD="$DB_PASSWORD"
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-wamsfirewatch-local-development-key-change-me}"
export INTERNAL_SERVICE_TOKEN="${INTERNAL_SERVICE_TOKEN:-wamsfirewatch-local-internal-token}"
export NOTIFICATION_SERVICE_TOKEN="${NOTIFICATION_SERVICE_TOKEN:-wamsfirewatch-local-notification-token}"
export RABBITMQ_URL="${RABBITMQ_URL:-amqp://wamsfirewatch:wamsfirewatch_dev_password@127.0.0.1:5672/%2F}"
export AUTH_SERVICE_URL="${AUTH_SERVICE_URL:-http://127.0.0.1:18111}"
export REPORT_SERVICE_URL="${REPORT_SERVICE_URL:-http://127.0.0.1:18112}"
export GEO_SERVICE_URL="${GEO_SERVICE_URL:-http://127.0.0.1:18113}"
export MEDIA_SERVICE_URL="${MEDIA_SERVICE_URL:-http://127.0.0.1:18114}"
export NOTIFICATION_SERVICE_URL="${NOTIFICATION_SERVICE_URL:-http://127.0.0.1:18115}"
export MEDIA_PUBLIC_URL="${MEDIA_PUBLIC_URL:-http://127.0.0.1:18000}"
export MEDIA_ROOT="${MEDIA_ROOT:-$ROOT/media_data}"
mkdir -p "$MEDIA_ROOT"
export API_BASE="${API_BASE:-http://127.0.0.1:18000/api}"
case "$SERVICE" in
  auth-service) DIR=auth_service; PORT=18111; DB=wamsfirewatch_auth ;;
  report-service) DIR=report_service; PORT=18112; DB=wamsfirewatch_reports ;;
  geolocation-service) DIR=geolocation_service; PORT=18113; DB=wamsfirewatch_geo ;;
  media-service) DIR=media_service; PORT=18114; DB=wamsfirewatch_media ;;
  notification-service) DIR=notification_service; PORT=18115; DB=wamsfirewatch_notifications ;;
  notification-worker) DIR=notification_service; DB=wamsfirewatch_notifications ;;
  api-gateway) DIR=api_gateway; PORT=18000 ;;
  web-ui)
    DIR=web_ui; PORT=15173
    ;;
  *) echo "Unknown service: $SERVICE" >&2; exit 2 ;;
esac
if [[ -d "$ROOT/$DIR/.venv" ]]; then source "$ROOT/$DIR/.venv/bin/activate"; elif [[ -d "$ROOT/.venv" ]]; then source "$ROOT/.venv/bin/activate"; else echo "No virtual environment found. Run ./scripts/setup-native.sh first." >&2; exit 1; fi
export DB_NAME="${DB_NAME:-${DB:-}}"
if [[ "$SERVICE" == "notification-worker" ]]; then
  cd "$ROOT/$DIR"
  exec python -m core.worker
fi
cd "$ROOT/$DIR"
if [[ "$SERVICE" == "web-ui" ]]; then
  exec python manage.py runserver "127.0.0.1:${PORT}"
fi
if [[ "$SERVICE" == "api-gateway" ]]; then
  exec python manage.py runserver "127.0.0.1:${PORT}"
fi
python manage.py migrate --noinput
if [[ "$SERVICE" == "auth-service" || "$SERVICE" == "report-service" ]]; then python manage.py shell -c "from core.ensure_schema import ensure_core_schema; ensure_core_schema()"; fi
exec python manage.py runserver "127.0.0.1:${PORT}"
