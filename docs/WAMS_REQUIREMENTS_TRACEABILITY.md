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
- Role changes are recorded in an audit table.

## Deployment

The only supported application deployment layout is `deploy/multi-server`: each service has its own Compose project and can be placed independently on any Docker host. Shared infrastructure (PostgreSQL, RabbitMQ, Consul server and Traefik) is deployed separately; each additional host runs one Consul client agent. See `docs/DEPLOYMENT_EVIDENCE.md` for the current runtime-validation status.

## Requirement mapping

| Requirement | Implementation |
|---|---|
| §2.1 REST business application | `api_gateway`, `report_service`, `geolocation_service`, `media_service` |
| §2.2 Authentication service | `auth_service` (tokens, roles, suspension, audit) |
| §2.3 UI/UX application | `web_ui` |
| §2.4 Asynchronous communication | RabbitMQ `report.created` flow: `report_service/core/events.py`, `notification_service/core/worker.py` |
| §2.5 Service registry/discovery | Consul server with every service registered and health-checked |
| §2.6 Reverse proxy / load balancer | Traefik with the Consul Catalog provider |
| §2.7 Multi-server deployment | `deploy/multi-server` (independent service deployment with flexible host placement) |
| §4 Deliverables | Git repository, technical report (PDF), demo checklist, deployment record |

## Verification

Automated: one Django test suite per service (`python manage.py test core`). Live deployment validation is pending; see `docs/DEPLOYMENT_EVIDENCE.md` for the required checks.
