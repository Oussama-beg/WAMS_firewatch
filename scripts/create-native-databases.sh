#!/usr/bin/env bash
# Create a dedicated PostgreSQL role and databases for host-native WAMS runs.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ -f .env.native ]]; then set -a; source .env.native; set +a; fi
DB_USER="${DB_USER:-wamsfirewatch}"
DB_PASSWORD="${DB_PASSWORD:-wamsfirewatch_dev_password}"
if ! command -v psql >/dev/null 2>&1; then echo "psql not found; install PostgreSQL client/server first." >&2; exit 1; fi
if [[ ! "$DB_USER" =~ ^[a-zA-Z_][a-zA-Z0-9_]*$ ]]; then echo "DB_USER must be a simple PostgreSQL identifier." >&2; exit 2; fi
sudo -u postgres psql -v ON_ERROR_STOP=1 -v db_user="$DB_USER" -v db_password="$DB_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'db_user', :'db_password')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname=:'db_user')
\gexec
SELECT format('ALTER ROLE %I WITH LOGIN CREATEDB PASSWORD %L', :'db_user', :'db_password')
\gexec
SQL
for db in wamsfirewatch_auth wamsfirewatch_reports wamsfirewatch_geo wamsfirewatch_media wamsfirewatch_notifications; do
  if ! sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='${db}'" | grep -q 1; then
    sudo -u postgres createdb --owner="$DB_USER" "$db"
  fi
done
echo "WAMS databases are ready. No FireWatch database was modified."
