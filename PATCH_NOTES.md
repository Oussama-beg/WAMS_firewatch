# WAMS FireWatch source update

This update is based on the uploaded WAMS_FireWatch source archive.

## Changes
- Reduced the account role choices to User, Authority, Authority Officer, and Administrator.
- Made authority report dashboard access checks consistently recognize `authority`, `officer`, and `admin` roles.
- Connected the Report Dashboard's summary cards to the existing authority dashboard API.
- Added administrator role editing to the Account Dashboard, including a role-change audit record.
- Fixed multipart report edits so empty latitude/longitude values are converted to `null` instead of being saved as empty strings.
- Added individual Remove controls for each point selected on the map.
- Changed the map to prioritize browser geolocation, then saved profile coordinates, and use a closer initial zoom.
- Added a safe, idempotent Geolocation schema repair at service startup so the missing `core_location` table is created without dropping existing data.
- Improved Django Admin form, table, select-widget, and helper-text contrast.

## Rebuild
From the directory containing `docker-compose.yml`:

```bash
docker compose config
docker compose up -d --build auth-service report-service geolocation-service api-gateway Django UI
```

Then check:

```bash
docker compose ps
docker compose logs --tail=80 geolocation-service api-gateway report-service
```

The Geolocation service startup now runs the schema repair helper after Django migrations. It does not delete or reset PostgreSQL volumes.

## Notes
- The Django UI map's browser geolocation prompt requires permission from the browser. If permission is denied, saved profile coordinates are used when available.
- In a multi-server deployment, set `REPORT_SERVICE_URL` to a network address reachable from the API Gateway host. The Compose hostname `http://report-service:8010` only resolves inside the same Docker network.
- No `.env` file, passwords, tokens, database volume, or user data are included in this source archive.
