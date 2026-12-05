# FireWatch — WAMS 2026 Microservices Pipeline

FireWatch is a community wildfire-reporting platform built as independently deployable Django microservices for the WAMS course project (UMBB, ING4 GL). Citizens submit geolocated fire reports and receive notifications about nearby reports. Authorities review reports, publish official updates and moderate accounts.

## Architecture

- `web_ui/` — Django Template UI (server-rendered HTML)
- `api_gateway/` — public API entry point; validates callers and coordinates services
- `auth_service/` — accounts, API tokens, roles, suspension, audit log and Django Admin
- `report_service/` — reports, comments, votes; publishes `report.created` events
- `geolocation_service/` — saved locations, distance computation and nearby-user matching
- `media_service/` — upload and serving of report media
- `notification_service/` — notification API and background worker
- PostgreSQL — separate databases for service domains
- RabbitMQ — durable event exchange and queue
- Consul — service registry and health checks
- Traefik — reverse proxy and load balancer using the Consul catalog

Asynchronous flow: **Report Service → `report.created` → RabbitMQ → Notification Worker → Geolocation Service → Notification Service**.

## Deployment model (the only supported deployment protocol)

Every application service is deployed independently. Each service has its own Compose project and deployment files under `deploy/multi-server/nodes/`. You can place any service on any Docker host, and run multiple instances of a service on different hosts. There is no fixed VM-A/VM-B service grouping and no all-in-one application Compose deployment.

Shared infrastructure is deployed separately from application services: the control-plane Compose file starts PostgreSQL, RabbitMQ, the Consul server and Traefik. Each additional Docker host runs one Consul client agent. These are infrastructure components, not application-service deployment bundles.

Start with [`deploy/multi-server/README.md`](deploy/multi-server/README.md). For each service you want on a host, configure that service's own `.env` and run its own `deploy.sh`. Use its `stop.sh` to stop only that service instance and remove its Consul registration.

## Roles

`user` (reports, comments, votes and own profile), `officer` (authority dashboard, report status and moderation of regular accounts) and `admin` (everything, including officer and administrator accounts). Role changes are recorded in an audit table.

## Automated tests

Each service has its own Django test suite in `core/tests.py`. Run tests inside the corresponding service container, for example:

```bash
docker compose --project-name YOUR_AUTH_INSTANCE --env-file deploy/multi-server/nodes/auth/.env \
  -f deploy/multi-server/nodes/auth/docker-compose.yml exec auth-service python manage.py test core
```

## Security notes

- Authentication uses DRF API tokens, not JWT.
- Internal service calls require the `X-Internal-Token` header.
- Secrets come from environment variables. Never commit `.env` files.
- Restrict PostgreSQL, RabbitMQ, Consul, Traefik dashboard and service ports to trusted hosts.
- The internal Traefik routes are not an authentication mechanism; retain internal-token validation.

## Documentation

- `docs/DEMO_CHECKLIST.md` — demo sequence
- `docs/TEACHER_DEMO_INDEX.md` — where to find each requirement
- `docs/WAMS_REQUIREMENTS_TRACEABILITY.md` — requirements mapping
- `docs/DEPLOYMENT_EVIDENCE.md` — current deployment validation status
