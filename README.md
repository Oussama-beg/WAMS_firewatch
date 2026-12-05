# FireWatch — WAMS 2026 Microservices Pipeline

FireWatch is a community wildfire-reporting platform built as a set of independently deployable Django microservices for the WAMS course project (UMBB, ING4 GL). Citizens submit geolocated fire reports and are notified when a report is made near a saved location. Authorities review reports, publish official updates and moderate accounts.

## Architecture

- `web_ui/` — Django Template UI (server-rendered HTML)
- `api_gateway/` — public API entry point; validates the caller and coordinates the services
- `auth_service/` — accounts, API tokens, roles, suspension, audit log, Django Admin
- `report_service/` — reports, comments, votes; publishes the `report.created` event
- `geolocation_service/` — saved locations, distance computation, matching of users to a report
- `media_service/` — upload and serving of report media
- `notification_service/` — notification API and the RabbitMQ worker (`core/worker.py`)
- PostgreSQL — one database per domain service
- RabbitMQ — durable `firewatch.events` exchange and `notifications.report-created` queue
- Consul — service registry and health checks
- Traefik — reverse proxy and load balancer fed by the Consul catalog

Asynchronous flow: **Report Service → `report.created` → RabbitMQ → Notification Worker → Geolocation Service (matching users) → Notification Service**.

## Roles

`user` (reports, comments, votes, own profile), `officer` (authority dashboard, report status, moderation of regular accounts) and `admin` (everything, including officer and administrator accounts). Role changes are recorded in an audit table.

## Run on one machine

Requirements: Docker Engine with the Compose plugin and about 4 GB of RAM.

```bash
cp .env.example .env        # replace the secrets for anything beyond local development
docker compose -p wamsfirewatch up -d --build --remove-orphans
docker compose -p wamsfirewatch ps
docker compose -p wamsfirewatch exec auth-service python manage.py createsuperuser
```

| What | URL |
|---|---|
| Website (through Traefik) | http://localhost:18080/ |
| RabbitMQ management | http://localhost:15673/ |
| Consul UI | http://localhost:18500/ui/ |
| Traefik dashboard | http://localhost:18081/dashboard/ |
| Service health | ports 18111 (auth), 18112 (report), 18113 (geolocation), 18114 (media), 18115 (notification), path `/health` |

## Deploy on two servers

`deploy/two-pc/` runs the system on two Linux servers (for example two VMs):

- **Server A** — PostgreSQL, RabbitMQ, Consul server, Traefik, web UI, Auth Service, API Gateway (`pc-a/docker-compose.yml`)
- **Server B** — Report, Geolocation, Media, Notification Service and Worker (`pc-b/docker-compose.yml`)

1. Install Docker on both servers and copy the repository to both.
2. In `deploy/two-pc`, copy `.env.example` to `.env`, set `PCA_IP` and `PCB_IP`, generate the secrets once, and use the same `.env` on both servers.
3. On server A: `./render-consul.sh`, then `docker compose -f pc-a/docker-compose.yml --env-file .env up -d --build`.
4. On server B: `docker compose -f pc-b/docker-compose.yml --env-file .env up -d --build`.
5. Open `http://<PCA_IP>:18080` and check Consul (`:18500`) and Traefik (`:18081`).

See `docs/DEPLOYMENT_EVIDENCE.md` for the verified deployment.

## One server per service

`deploy/multi-server/` provides a control-plane Compose file plus one folder per service (Compose file, Consul agent and service definition), so every microservice can run on its own server.

## Automated tests

Each service has a Django test suite in `core/tests.py`, run inside its container:

```bash
docker compose -p wamsfirewatch exec auth-service python manage.py test core
```

## Security notes

- Authentication uses DRF API tokens, not JWT.
- Internal service calls require the `X-Internal-Token` header.
- Secrets come from environment variables. Never commit `.env`; the repository ignores it.
- Restrict PostgreSQL, RabbitMQ, Consul and service ports to trusted hosts.

## Documentation

`docs/DEMO_CHECKLIST.md` (demo sequence), `docs/TEACHER_DEMO_INDEX.md` (where to find each requirement), `docs/WAMS_REQUIREMENTS_TRACEABILITY.md` (requirements mapping) and `docs/DEPLOYMENT_EVIDENCE.md` (deployment record).
