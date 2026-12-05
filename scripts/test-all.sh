#!/usr/bin/env bash
# Run checks and tests for each Django service independently.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

for service in auth-service report-service geolocation-service media-service notification-service api-gateway; do
  ./scripts/test-service.sh "$service"
done

echo "All FireWatch service test suites passed."
