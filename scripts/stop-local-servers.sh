#!/usr/bin/env bash
# Stop containers but preserve PostgreSQL, RabbitMQ, Consul, and media volumes.
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose -f docker-compose.yml -f docker-compose.local-servers.yml down
