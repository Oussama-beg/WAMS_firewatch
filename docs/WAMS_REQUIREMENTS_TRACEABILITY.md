# WAMS 2026 Technical Report — Requirements Traceability

## Project context

FireWatch is a community fire-reporting platform. Citizens submit geolocated fire reports and can receive notifications about nearby reports. Authorities can manage reports and provide official status updates. The project is implemented as independently deployable Django services with a Django Template UI.

**Before submission:** obtain instructor approval for the topic (§1, p.1), confirm the group has 4–5 students, and add the group members, server IPs, screenshots, API examples, test results and deployment evidence.

## Business needs and target users

- Public visitors: view public fire reports and information.
- Registered users: create reports, manage profile/location preferences, comment/vote and receive notifications.
- Authorities/administrators: review and update reports and manage accounts according to assigned permissions.

## Functional and technical constraints

- REST/JSON interface and CRUD/business endpoints.
- Dedicated token authentication service and roles.
- Django Template UI consuming the API Gateway.
- RabbitMQ asynchronous report-created event.
- Consul service registry/health checks.
- Traefik reverse proxy and routing.
- Separate service deployment on distinct hosts for final WAMS demonstration.

## Service responsibilities

| Service | Responsibility | Owned data |
|---|---|---|
| Auth | Accounts, tokens, roles, permissions | WAMS Auth DB |
| Report | Reports, comments, votes | WAMS Reports DB |
| Geolocation | Saved locations, distance/matching | WAMS Geo DB |
| Media | Upload metadata and media files | WAMS Media DB + volume |
| Notification | Notification records and delivery | WAMS Notifications DB |
| Worker | Consume RabbitMQ events and request nearby matching | Uses Notification DB |
| API Gateway | Public API routing, authentication-aware coordination | No business DB |
| Frontend | Web UI | None |

## Asynchronous workflow

1. A user submits a report through the Django Template UI.
2. The API Gateway forwards the request to Report Service.
3. Report Service stores the report and publishes `report.created` to the durable RabbitMQ exchange/queue.
4. Notification Worker consumes the event.
5. The worker calls Geolocation Service to find matching users.
6. The worker creates notifications and invokes configured delivery channels.

## Security model

- Auth Service issues DRF API tokens.
- API Gateway obtains the current user from Auth Service for authenticated actions.
- Internal service requests use `X-Internal-Token`.
- Roles are represented in the account model; demonstrate role checks with actual test accounts.
- Production deployment must add TLS, firewall restrictions, stronger secret management and rate limiting.

## Deployment model

Document actual node names, OS versions, private IP addresses, deployed service, exposed ports, Consul health status, Traefik route and date/time of validation. Do not label a single-PC Compose simulation as a multi-server deployment.

## Test results

Fill this table only after executing the tests in the target environment.

| Test | Command / action | Result | Evidence |
|---|---|---|---|
| Django system checks | `./scripts/test-all.sh` | Pending execution | Attach terminal output |
| Authentication | Register/login/profile with token | Pending execution | Screenshot/API response |
| CRUD | Create/read/update/delete report | Pending execution | API response |
| RabbitMQ | Publish report and consume event | Pending execution | Queue + worker log |
| Consul | Verify all service health checks | Pending execution | Consul screenshot |
| Traefik | Verify API/Django UI routers | Pending execution | Dashboard screenshot |
| Multi-server | Verify distinct hosts/IPs | Pending execution | `hostname -I`, `docker ps`, Consul nodes |

## Page 3 architecture illustration — component-by-component mapping

The page-3 figure is an example architecture, while the mandatory minimums are explicitly listed in §2.1–§2.7. The following table prevents optional diagram components from being mistakenly presented as completed.

| Component shown in the PDF figure | Project mapping | Status |
|---|---|---|
| API Gateway | `api_gateway/` | Implemented |
| Service Layer / Services A, B, C | Auth, Report, Geolocation, Media and Notification Django services | Implemented |
| Authorization Server | `auth_service/` with token and role checks | Implemented |
| Service Registry | Consul | Implemented/configured; multi-host validation pending |
| Distributed Messaging / Queue | RabbitMQ + `notification-worker` | Implemented |
| Queue Management Interface | RabbitMQ Management UI (`http://localhost:15673/` in local Docker mode) | Implemented |
| Load Balancer / Reverse Proxy | Traefik with Consul Catalog routing | Implemented/configured; multi-host validation pending |
| Database Layer | Separate PostgreSQL database per domain service | Implemented |
| Database Replication | PostgreSQL replication between database nodes | Not implemented in this edition |
| Distributed Cache | Redis or another distributed cache | Not implemented in this edition |
| Metrics collection | Prometheus | Not implemented in this edition |
| Metrics visualization | Grafana | Not implemented in this edition |
| Log processing | Logstash | Not implemented in this edition |
| Log indexing/storage | Elasticsearch | Not implemented in this edition |
| Log visualization | Kibana | Not implemented in this edition |

The last five optional infrastructure capabilities are not among the explicit §2.1–§2.7 minimum list. Add them only if the instructor expects the full illustrative diagram rather than the stated minimum requirements.
