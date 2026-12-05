# Teacher Demo Index — WAMS 2026

Quick navigation for the presentation. The assignment requirements are in `Projet_WAMS_2026` §§2–4.

| Requirement | Where to open in the source | What to show |
|---|---|---|
| REST business API (§2.1) | `api_gateway/core/views.py`; `report_service/core/views.py`; `geolocation_service/core/views.py`; `media_service/core/views.py` | Report create/list/detail/update/delete, comments, votes, upload and nearby endpoints |
| Authentication + roles (§2.2) | `auth_service/core/views.py`; `auth_service/core/models.py`; `auth_service/core/admin.py` | Token from login, profile endpoint, user vs officer vs administrator permissions |
| Web UI/UX (§2.3) | `web_ui/core/views.py`; `web_ui/templates/core/`; `web_ui/static/core/site.css` | Login, report feed, report submission, authority dashboard |
| RabbitMQ async flow (§2.4) | `report_service/core/events.py`; `notification_service/core/worker.py` | `report.created` event, durable queue, worker-created nearby notification |
| Consul registry (§2.5) | `deploy/multi-server/host-agent/`; `deploy/multi-server/scripts/deploy-service.sh` | Each host has one Consul agent; each independently deployed service registers its IP, port and health check |
| Traefik proxy/load balancer (§2.6) | `deploy/multi-server/control-plane.compose.yml`; service tags in `scripts/deploy-service.sh` | UI/API routes; internal service routes; multiple instances of one service balanced by Traefik |
| Multi-server deployment (§2.7) | `deploy/multi-server/README.md`; `nodes/*/docker-compose.yml` | Place any independently deployed service on either VM; duplicate a service to demonstrate load balancing |
| Git repository (§4) | Project root and `.gitignore` | Repository with `.env` excluded |
| Deployment validation | `docs/DEPLOYMENT_EVIDENCE.md` | What has and has not been runtime-tested |

## Useful commands

Run these from the project root, replacing `report` and the project name with the service instance you deployed.

```bash
# On the host running a Report Service instance
cd deploy/multi-server/nodes/report
docker compose --project-name report-vm-a --env-file .env -f docker-compose.yml ps
docker compose --project-name report-vm-a --env-file .env -f docker-compose.yml logs -f report-service

# Consul checks (use 18500 on the control-plane host)
curl http://CONTROL_PLANE_IP:18500/v1/catalog/services
curl 'http://CONTROL_PLANE_IP:18500/v1/health/state/critical'

# Traefik logs on the control-plane host
docker compose --env-file .env -f deploy/multi-server/control-plane.compose.yml logs -f traefik
```
