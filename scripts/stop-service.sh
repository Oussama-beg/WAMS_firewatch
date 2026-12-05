#!/usr/bin/env bash
# Stop only the selected service container; shared dependencies and other services remain running.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ $# -ne 1 ]]; then echo "Usage: $0 <compose-service-name>"; exit 2; fi
docker compose stop "$1"
