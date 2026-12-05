# WAMS 2026 — Requirements Traceability

## Context

FireWatch is a community fire-reporting platform. Citizens submit geolocated reports and receive notifications about nearby reports; authorities manage reports, publish official updates and moderate accounts. It is implemented as independently deployable services behind an API Gateway.

## Users and needs

- Public visitors: view public fire reports.
- Registered users: create reports, comment and vote, manage profile and alert preferences, receive notifications.
- Authority officers: review reports, update status, add notes, moderate regular accounts.
- Administrators: all officer rights plus management of officer and administrator accounts.

## Service responsibilities

| Service | Responsibility | Owned data |
|---|---|---|
| Auth | Accounts, tokens, roles, suspension, role-change audit | wamsfirewatch_auth |
| Report | Reports, comments, votes, authority updates | wamsfirewatch_reports |
| Geolocation | Saved locations, distance, matching users to a report | wamsfirewatch_geo |
| Media | Upload metadata and media files | wamsfirewatch_media + volume |
| Notification | Notification records and delivery channels | wamsfirewatch_notifications |
| Worker | Consumes RabbitMQ events and requests nearby matching | notification database |
| API Gateway | Public API, authentication-aware coordination | none |
| Web UI | Presentation layer | none |

## Asynchronous workflow

1. A user submits a report through the UI; the Gateway forwards it to the Report Service.
2. The Report Service stores the report and publishes `report.created` to the durable exchange `firewatch.events`.
3. RabbitMQ stores the event in `notifications.report-created`.
4. The Notification Worker consumes the event and calls the Geolocation Service to find matching users.
5. The worker checks each user's preferences with the Auth Service, creates the notification and triggers the enabled delivery channels.

## Security model

- The Auth Service issues API tokens; the Gateway resolves the current user through it for every authenticated action.
- Roles (user, officer, admin) are enforced in the Gateway: 401 without a token, 403 for insufficient role.
- Internal requests use the `X-Internal-Token` header; secrets come from environment variables.
- The internal Traefik routes are restricted to private networks; they add reachability control but not authentication.
- Role changes are recorded in an audit table.

## Deployment

Each component is its own Compose stack (`deploy/portable`), started with `wams.sh`. Every service stack registers itself in Consul through a `consul-register` container. Traefik builds its routes from the Consul catalog: a public entrypoint for the UI and API, and an internal `/svc/<service>` entrypoint used for service-to-service calls, which are therefore discovered through Consul and load balanced. Services with several instances (for example `wams-report`) are balanced and health-checked. The reference deployment uses two servers (192.168.56.11 and 192.168.56.12); see `docs/DEPLOYMENT_EVIDENCE.md`.

## Requirement mapping

| Requirement | Implementation |
|---|---|
| §2.1 REST business application | `api_gateway`, `report_service`, `geolocation_service`, `media_service` |
| §2.2 Authentication service | `auth_service` (tokens, roles, suspension, audit) |
| §2.3 UI/UX application | `web_ui` |
| §2.4 Asynchronous communication | RabbitMQ `report.created` flow: `report_service/core/events.py`, `notification_service/core/worker.py` |
| §2.5 Service registry/discovery | Consul server; every instance registers itself with an HTTP health check (`deploy/portable/registrar`, `service.json`); service-to-service calls are resolved from the catalog through Traefik's internal routes |
| §2.6 Reverse proxy / load balancer | Traefik (`deploy/portable/traefik`) with the Consul Catalog provider; public and internal entrypoints; health checks and load balancing across instances |
| §2.7 Multi-server deployment | `deploy/portable`: independent per-service stacks placed on two servers |
| §4 Deliverables | Git repository, technical report (PDF), demo checklist, deployment record |

## Verification

Automated: one Django test suite per service (`python manage.py test core`). Deployed system: see the verified results in `docs/DEPLOYMENT_EVIDENCE.md`.
