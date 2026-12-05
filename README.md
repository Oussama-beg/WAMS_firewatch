# FireWatch — WAMS 2026 Microservices Pipeline

FireWatch is a community wildfire-reporting platform built as independently deployable Django microservices for the WAMS course project (UMBB, ING4 GL). Citizens submit geolocated fire reports and receive notifications about nearby reports. Authorities review reports, publish official updates and moderate accounts.

## Architecture

- `web_ui/` — Django Template UI (server-rendered HTML)
- `api_gateway/` — public API entry point; validates callers and coordinates the services
- `auth_service/` — accounts, API tokens, roles, suspension, audit log and Django Admin
- `report_service/` — reports, comments, votes; publishes `report.created` events
- `geolocation_service/` — saved locations, distance computation and nearby-user matching
- `media_service/` — upload and serving of report media
- `notification_service/` — notification API and the RabbitMQ worker (`core/worker.py`)
- PostgreSQL — one database per domain service
- RabbitMQ — durable `firewatch.events` exchange and `notifications.report-created` queue
- Consul — service registry and health checks
- Traefik — reverse proxy and load balancer fed by the Consul catalog

Asynchronous flow: **Report Service → `report.created` → RabbitMQ → Notification Worker → Geolocation Service → Notification Service**.

## Deployment: any service on any server (`deploy/portable`)

This is the deployment that was validated on two virtual servers. Every component is its own Docker Compose stack, started with `deploy/portable/wams.sh`. A stack needs only the shared `.env` and the address of the server it runs on, so any stack can be placed on any server and moved later.

- **Registration:** each service stack contains a `consul-register` container that registers the service in Consul (address, port, HTTP health check, Traefik tags) and removes it when the stack stops.
- **Routing:** Traefik builds its routes from the Consul catalog.
  - Public entrypoint (`:18080`): `/` goes to the web UI; `/api`, `/media-files` and `/health` go to the API Gateway.
  - Internal entrypoint (`:18082`): `/svc/auth`, `/svc/report`, `/svc/geolocation`, `/svc/media`, `/svc/notification` and `/svc/gateway`. The gateway, geolocation and notification services call each other through these routes, so every service-to-service call is discovered through Consul and load balanced by Traefik. The routes are limited to private networks and each service still checks its internal token.
- **Load balancing and failover:** several instances registered under the same name are balanced by Traefik; unhealthy instances are dropped by the Consul and Traefik health checks.

Reference layout on two servers:

| VM-A (192.168.56.11) | VM-B (192.168.56.12) |
|---|---|
| consul, traefik, postgres, rabbitmq | report (instance 1) |
| auth, gateway, web-ui | geolocation, media, notification |
| report (instance 2) | |

Quick start, on each server:

```bash
cd deploy/portable
cp .env.example .env        # NODE_IP = this server; shared addresses and secrets identical on every server
```

Server A (infrastructure first):

```bash
./wams.sh consul up && ./wams.sh postgres up && ./wams.sh rabbitmq up && ./wams.sh traefik up
./wams.sh auth up && ./wams.sh gateway up && ./wams.sh web-ui up
```

Server B (the first report instance runs the database migrations, so start it first):

```bash
./wams.sh report up && ./wams.sh geolocation up && ./wams.sh media up && ./wams.sh notification up
```

Then, on server A: `./wams.sh report up 2` starts a second report instance. Stop one instance with `./wams.sh report down 2`. Full instructions and checks: [`deploy/portable/README.md`](deploy/portable/README.md).

| What | URL |
|---|---|
| Website and API (through Traefik) | `http://<TRAEFIK_IP>:18080/` |
| Consul UI | `http://<CONSUL_IP>:18500/ui/` |
| Traefik dashboard | `http://<TRAEFIK_IP>:18081/dashboard/` |
| RabbitMQ management | `http://<RABBITMQ_IP>:15673/` |

Other layouts are kept for reference: `deploy/multi-server` (control plane plus one Consul agent per host) and `deploy/two-pc` (two fixed groups of services). They are not covered by the validation results in `docs/DEPLOYMENT_EVIDENCE.md`.

## Run on one machine (development)

```bash
cp .env.example .env
docker compose up -d --build
docker compose exec auth-service python manage.py createsuperuser
```

Website `http://localhost:18080/`, Consul `http://localhost:18500/ui/`, Traefik dashboard `http://localhost:18081/dashboard/`, RabbitMQ `http://localhost:15673/`.

## Roles

`user` (reports, comments, votes and own profile), `officer` (authority dashboard, report status and moderation of regular accounts) and `admin` (everything, including officer and administrator accounts). Role changes are recorded in an audit table.

## Automated tests

Each service has its own Django test suite in `core/tests.py`. Run it inside the service container; the Compose project is named `wams-<stack>` (`wams-report-2` for a second instance):

```bash
cd deploy/portable
docker compose -p wams-auth --env-file .env -f auth/docker-compose.yml exec auth-service python manage.py test core
```

## Security notes

- Authentication uses DRF API tokens, not JWT.
- Internal service calls require the `X-Internal-Token` header; the internal Traefik routes only add network restriction and are not an authentication mechanism.
- Secrets come from environment variables. Never commit `.env` files.
- Restrict PostgreSQL, RabbitMQ, Consul, the Traefik dashboard and service ports to trusted hosts.

## Documentation

- `docs/DEMO_CHECKLIST.md` — demo sequence
- `docs/TEACHER_DEMO_INDEX.md` — where to find each requirement
- `docs/WAMS_REQUIREMENTS_TRACEABILITY.md` — requirements mapping
- `docs/DEPLOYMENT_EVIDENCE.md` — deployment record and verified results
