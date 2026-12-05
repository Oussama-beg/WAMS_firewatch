# WAMS UI migration: React to Django Templates

The WAMS web interface has been moved from the old React/Vite `frontend/` application to `web_ui/`, a Django application that renders server-side HTML templates.

## What changed

- Removed the React/Vite frontend directory and its Node.js runtime from the WAMS deployment.
- Added `web_ui/core/views.py`, Django URL routes, HTML templates, CSS and Leaflet map rendering.
- The Django UI keeps the API token in a signed-cookie Django session and calls the existing API Gateway server-to-server.
- Kept the REST API, authentication service, report service, geolocation service, media service, notification service, RabbitMQ worker, Consul and Traefik.
- Updated local and multi-server Compose/Consul configurations to route the website to `web-ui:8000`.
- Kept the WAMS Compose project name and WAMS database/media/broker/Consul volumes. The old GP/FireWatch project has a separate Compose project name and is not targeted by these commands.

## Start the new WAMS stack without touching the old GP stack

From this directory:

```bash
cp .env.example .env
docker compose -p wamsfirewatch config
docker compose -p wamsfirewatch up -d --build --remove-orphans
docker compose -p wamsfirewatch ps
```

`--remove-orphans` removes the former React frontend container from the **WAMS** Compose project, if it exists. It does not remove the older GP/FireWatch containers and does not delete named volumes.

Open `http://localhost:18080/`.

To stop only WAMS:

```bash
docker compose -p wamsfirewatch down
```

Do not add `-v` unless you intentionally want to delete WAMS databases, uploads, RabbitMQ state and Consul state.

## UI pages

- `/welcome/`, `/home/`, `/auth/`
- `/map/`, `/report/submit/`, `/reports/<id>/`, `/reports/<id>/edit/`
- `/reports/history/`, `/nearby/`, `/notifications/`
- `/profile/settings/`, `/help/`
- `/authority/`, `/authority/reports/<id>/`, `/authority/accounts/`

The map uses Leaflet and OpenStreetMap tiles. The rest of the UI is rendered by Django Templates. The existing API endpoints remain under `/api/`.

## Important

The current execution environment used to prepare this archive does not have Docker installed, so the stack has been prepared but could not be started or live-tested here. Run the commands above on your Fedora machine. If Docker reports an error, send the output of `docker compose -p wamsfirewatch ps` and `docker compose -p wamsfirewatch logs --tail=100 web-ui`.
