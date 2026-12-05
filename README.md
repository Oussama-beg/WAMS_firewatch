# WAMS 2026 — FireWatch Microservices Pipeline

This is an **independent WAMS edition** of the FireWatch application. It is copied from the GP project but isolated from the existing GP/FireWatch runtime. The business domain remains community fire reporting; the WAMS PDF also requires a group of 4–5 students and instructor approval of a distinct topic (§1, p.1). Confirm the topic with the instructor before treating it as formally validated.

## 1. WAMS assignment checklist (mapped to Projet_WAMS_2026)

The table below maps the assignment PDF to implementation evidence and a live demonstration. `Implemented in code` means the relevant source/configuration exists; it does not claim a successful live deployment on physical servers.

| PDF requirement | Implementation in this project | Evidence / demonstration | Status |
|---|---|---|---|
| §2.1 REST business application (p.1) | Django REST-style JSON endpoints through `api_gateway/core/views.py`; report CRUD, comments, votes and authority updates in `report_service/core/views.py`; geolocation and media APIs in their services | Register/login, create/list/read/update/delete a report, vote, upload media; show `/api/...` requests | Implemented in code; runtime test required |
| §2.2 Dedicated authentication service (p.1) | `auth_service/`; DRF token authentication; registration/login, password change, profile, roles and admin moderation | Show token returned by login; call authenticated profile endpoint; show unauthorized request rejected; show role-protected admin route | Implemented in code; role audit still recommended |
| §2.3 Web UI/UX (p.2) | Django Template application in `web_ui/`; server-side views call the API Gateway and render HTML pages | Open web UI, register/login, submit a report and inspect reports | Implemented in code; runtime test required |
| §2.4 Asynchronous communication / RabbitMQ (p.2) | `report_service/core/events.py` publishes durable `report.created`; `notification_service/core/worker.py` consumes the event and asks Geolocation for matching users | Create a report, show RabbitMQ queue `notifications.report-created`, show worker log and resulting notification | Implemented in code; runtime test required |
| §2.5 Service Registry / Discovery / Consul (p.2) | Consul in `docker-compose.yml`; service catalog in `deploy/consul/local-services.json`; per-node Consul client and service definitions in `deploy/multi-server/nodes/*/` | Open Consul UI and show registered services and passing health checks | Local catalog configured; multi-host registration requires IP configuration and live validation |
| §2.6 Reverse proxy / load balancer / Traefik (p.2) | Traefik in `docker-compose.yml`, Consul Catalog provider, API and Django UI routers declared as Consul service tags | Open website through Traefik port; inspect Traefik dashboard and router/service list | Configured in code; live routing/load-balancing test required |
| §2.7 Multi-server deployment (p.2) | `deploy/multi-server/control-plane.compose.yml` and one node Compose/Consul configuration per backend service under `deploy/multi-server/nodes/` | Show each service on a different host/IP, Consul nodes and health checks; provide screenshots/terminal output | Deployment templates supplied; **not proven until run on distinct physical/VM servers** |
| §4 Git repository (p.2) | Project source tree and `.gitignore` | Push this directory to a new Git repository | Ready to initialize/push |
| §4 Technical report PDF (p.2) | `docs/WAMS_REQUIREMENTS_TRACEABILITY.md` provides a report outline and evidence checklist | Export/expand the technical report to PDF | Outline supplied; final PDF still needs to be produced |
| §4 Presentation + live demo (p.2) | `docs/DEMO_CHECKLIST.md` | Follow the demonstration sequence | Checklist supplied; live demo remains to be performed |
| §4 Multi-server deployment proof (p.2) | `docs/DEPLOYMENT_EVIDENCE.md` | Capture node IPs, Consul catalog, Traefik routes and health checks | Evidence guide supplied; real evidence must be captured |

### Evaluation weights (PDF p.4)

- Conception: **25%**
- Implementation: **30%**
- Multi-server deployment: **20%**
- Asynchronous communication + security: **15%**
- Presentation + documentation: **10%**

## 2. Architecture

- `web_ui/`: Django Template UI (server-rendered HTML; no React or Node runtime)
- `api_gateway/`: public API entry point and service coordination
- `auth_service/`: accounts, tokens, roles, permissions and Django Admin
- `report_service/`: reports, comments, votes and report-created events
- `geolocation_service/`: saved locations, distance calculations and nearby matching
- `media_service/`: uploaded media storage
- `notification_service/`: notification API and RabbitMQ worker (`core/worker.py`)
- PostgreSQL: separate database per domain service
- RabbitMQ: durable asynchronous report-created event queue
- Consul: service registration/health checks/discovery catalog
- Traefik: reverse proxy using Consul Catalog

The RabbitMQ flow is: **Report Service → `report.created` event → RabbitMQ → Notification Worker → Geolocation Service matching → Notification Service**.

## 3. Isolation from the GP FireWatch project

This WAMS copy is deliberately independent:

- Compose project name: `wamsfirewatch`
- No `external: true` volumes and no references to `firewatch9_*` volumes
- Compose-managed volumes are prefixed by the WAMS project name
- Dedicated database names: `wamsfirewatch_auth`, `wamsfirewatch_reports`, `wamsfirewatch_geo`, `wamsfirewatch_media`, `wamsfirewatch_notifications`
- Dedicated PostgreSQL/RabbitMQ development credentials
- Dedicated local-server subnet: `172.31.251.0/24`
- Different host ports from the GP project
- `.env` and `.env.native` are local-only and ignored by Git; the uploaded GP `.env` was intentionally not copied

**Do not run `docker compose down -v` unless you intentionally want to delete WAMS data.** It will not target GP volumes, but it will delete WAMS volumes.

## 4. Run with Docker

The Compose project name is `wamsfirewatch`; it is separate from the older GP/FireWatch Compose project. The `--remove-orphans` option removes the previous WAMS React frontend container only; it does not remove the GP project or named WAMS data volumes.

Requirements: Docker Engine + Compose plugin, at least 4 GB RAM (more recommended).

```bash
cd WAMS_FireWatch
cp .env.example .env
# Edit .env and replace all secrets before using beyond local development.
docker compose config
docker compose -p wamsfirewatch up -d --build --remove-orphans
docker compose -p wamsfirewatch ps
```

Open:

- Website via Traefik: `http://localhost:18080/`
- Direct Django Template UI: `http://localhost:15173/`
- RabbitMQ management UI: `http://localhost:15673/` (WAMS broker credentials from `.env`)
- Consul UI: `http://localhost:18500/ui/`
- Traefik dashboard: `http://localhost:18081/dashboard/`
- Django Admin: `http://localhost:18111/admin/`
- Direct backend health checks: auth `18111`, reports `18112`, geolocation `18113`, media `18114`, notifications `18115` (append `/health`)

Create the first administrator:

```bash
docker compose -p wamsfirewatch exec auth-service python manage.py createsuperuser
```

Run tests:

```bash
./scripts/test-all.sh
# or one service at a time
./scripts/test-service.sh report-service
```

Start only one container/service and its Compose dependencies:

```bash
./scripts/start-service.sh report-service
./scripts/stop-service.sh report-service
```

## 5. Run without Docker (native Fedora/Linux)

This mode uses **separate Python virtual environments** for each Django service and the Django Template UI. It does not share Python packages with the GP project. You must install/run the infrastructure locally or point the environment variables to separate WAMS infrastructure.

Prerequisites:

- Python 3.11/3.12 and `python3-venv`
- PostgreSQL server/client
- RabbitMQ server (needed for async notifications)
- Optional for WAMS registry/proxy demonstrations: Consul and Traefik installed natively

Prepare separate Python environments for the Django services and Django Template UI:

```bash
./scripts/setup-native.sh
cp .env.native.example .env.native   # setup script creates this if missing
nano .env.native
./scripts/create-native-databases.sh
```

Start PostgreSQL and RabbitMQ using your Linux service manager. The database helper creates only the WAMS role and WAMS databases. It does not alter FireWatch databases.

To run the service tests natively after preparing PostgreSQL, use `./scripts/test-native-service.sh auth-service` (replace the service name as needed).

Start each component in its own terminal:

```bash
./scripts/start-native-service.sh auth-service
./scripts/start-native-service.sh report-service
./scripts/start-native-service.sh geolocation-service
./scripts/start-native-service.sh media-service
./scripts/start-native-service.sh notification-service
./scripts/start-native-service.sh notification-worker
./scripts/start-native-service.sh api-gateway
./scripts/start-native-service.sh web-ui
```

Native URLs:

- Django Template UI: `http://127.0.0.1:15173/`
- API Gateway: `http://127.0.0.1:18000/`
- Auth Admin: `http://127.0.0.1:18111/admin/`

For the native Django UI, set `API_BASE` to the API Gateway URL. To connect to infrastructure on another host, set `DB_HOST`, `RABBITMQ_URL`, and the service URL variables in `.env.native` accordingly.

## 6. Multi-server deployment

The assignment's §2.7 says each microservice must run on a distinct server. The local `docker-compose.local-servers.yml` is only a **single-machine network simulation**, not final proof. For actual multi-server deployment:

1. Prepare a control-plane host for PostgreSQL, RabbitMQ, Consul server and Traefik. From `deploy/multi-server/`, copy `.env.example` to `.env` and start `docker compose -f control-plane.compose.yml up -d --build`.
2. Prepare separate hosts/VMs for Auth, Report, Geolocation, Media, Notification and API Gateway services. Copy/clone the same `WAMS_FireWatch` repository onto each node so the relative Docker build contexts resolve.
3. On each node, copy that node folder’s `.env.example` to `.env` and configure its real IP addresses and shared WAMS-only secrets. Start the node from its own directory with `docker compose up -d --build`.
4. Configure each Consul agent's `retry_join` with the control-plane IP and the service registration file with that node's real IP.
5. Configure the control-plane `.env` with all node IPs; expose only required ports and restrict them with firewall rules.
6. Start control-plane infrastructure, then each backend node and the dedicated API Gateway node, then the Django Template UI.
7. Verify health checks and Consul registration from the control-plane UI.

See `docs/DEPLOYMENT_EVIDENCE.md`. Never use the GP project's secrets, PostgreSQL data directory, RabbitMQ volume, Consul data directory or Compose project name.

## 7. Important implementation notes / limitations

- The current project uses DRF token authentication (`Token`/`Bearer` header), not JWT. This satisfies token-based authentication; do not describe it as JWT in the presentation.
- RabbitMQ is used for the report-created notification flow, not merely installed as an unused container.
- The local Compose Consul catalog uses Docker service DNS names. Multi-server nodes must register their actual reachable IP addresses through their Consul agents.
- The multi-server templates include a dedicated API Gateway node as well as separate Auth, Report, Geolocation, Media and Notification nodes. The multi-server templates are starting configurations. Firewall, TLS, secret management, production-grade database replication/backups, and real host connectivity still need environment-specific configuration.
- The assignment's page-3 architecture image includes optional supporting components such as distributed cache, database replication and monitoring/logging. The minimum mandatory numbered requirements are listed in §2.1–§2.7; do not claim Redis/replication/Prometheus/Grafana/ELK are implemented unless you add and demonstrate them.
- The PDF requires the topic to be approved by the instructor (§1, p.1). This repository cannot establish that approval.

## 8. Security and data safety

- Never commit `.env`, `.env.native`, real tokens or passwords.
- Replace development secrets before deployment.
- Restrict PostgreSQL, RabbitMQ, Consul and service ports to trusted hosts.
- Use HTTPS/TLS and firewall rules in a real deployment.
- Keep each microservice's database ownership separate; do not make Report Service query the Auth database directly.
