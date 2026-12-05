# Teacher Demo Index — WAMS 2026

Quick navigation for the presentation. The assignment requirements are in `Projet_WAMS_2026` §§2–4.

| Requirement | Where to open in the source | What to show |
|---|---|---|
| REST business API (§2.1) | `api_gateway/core/views.py`; `report_service/core/views.py`; `geolocation_service/core/views.py`; `media_service/core/views.py` | Report create/list/detail/update/delete, comments, votes, upload and nearby endpoints |
| Authentication + roles (§2.2) | `auth_service/core/views.py`; `auth_service/core/models.py`; `auth_service/core/admin.py` | Token from login, profile endpoint, user vs officer vs administrator permissions |
| Web UI/UX (§2.3) | `web_ui/core/views.py`; `web_ui/templates/core/`; `web_ui/static/core/site.css` | Login, report feed, report submission, authority dashboard |
| RabbitMQ async flow (§2.4) | `report_service/core/events.py`; `notification_service/core/worker.py` | `report.created` event, durable queue, worker-created nearby notification |
| Consul registry (§2.5) | `deploy/two-pc/consul/services.json.tpl`; `deploy/multi-server/nodes/*/consul-service.hcl` | Registered services and passing health checks |
| Traefik proxy/load balancer (§2.6) | `deploy/two-pc/pc-a/docker-compose.yml`; Consul service tags | UI and API routes through Traefik; the API router has higher priority than the UI router |
| Multi-server deployment (§2.7) | `deploy/two-pc/`; `deploy/multi-server/` | vm-a (192.168.56.11) and vm-b (192.168.56.12) running their services; Consul checks |
| Git repository (§4) | Project root and `.gitignore` | Repository with `.env` excluded |
| Deployment proof (§4) | `docs/DEPLOYMENT_EVIDENCE.md` | Server addresses and verified results |

## Useful commands (from `deploy/two-pc`)

```bash
docker compose -f pc-a/docker-compose.yml --env-file .env ps                          # on vm-a
docker compose -f pc-b/docker-compose.yml --env-file .env ps                          # on vm-b
docker compose -f pc-b/docker-compose.yml --env-file .env logs -f notification-worker  # on vm-b
curl -s http://192.168.56.11:18500/v1/catalog/services
curl -s http://192.168.56.11:18500/v1/health/state/critical
docker compose -f pc-a/docker-compose.yml --env-file .env exec rabbitmq rabbitmqctl list_queues name messages consumers
```
