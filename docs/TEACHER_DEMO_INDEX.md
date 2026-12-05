# Teacher Demo Index — WAMS 2026

Quick navigation for the presentation. The assignment requirements are in `Projet_WAMS_2026` §§2–4.

| Requirement | Where to open in the source | What to show |
|---|---|---|
| REST business API (§2.1) | `api_gateway/core/views.py`; `report_service/core/views.py`; `geolocation_service/core/views.py`; `media_service/core/views.py` | Report create/list/detail/update/delete, comments, votes, upload and nearby endpoints |
| Authentication + roles (§2.2) | `auth_service/core/views.py`; `auth_service/core/models.py`; `auth_service/core/admin.py` | Token from login, profile endpoint, user vs officer vs administrator permissions |
| Web UI/UX (§2.3) | `web_ui/core/views.py`; `web_ui/templates/core/`; `web_ui/static/core/site.css` | Login, report feed, report submission, authority dashboard |
| RabbitMQ async flow (§2.4) | `report_service/core/events.py`; `notification_service/core/worker.py` | `report.created` event, durable queue, worker-created nearby notification |
| Consul registry/discovery (§2.5) | `deploy/portable/<stack>/service.json`; `deploy/portable/registrar/register.sh` | Each service instance registers its address, port and health check; services find each other through Traefik's Consul-backed `/svc/*` routes |
| Traefik proxy/load balancer (§2.6) | `deploy/portable/traefik/`; Consul tags in `service.json` | Public and internal routes; two `wams-report` instances balanced and health-checked |
| Multi-server deployment (§2.7) | `deploy/portable/README.md`; `deploy/portable/wams.sh` | Services on vm-a and vm-b; any stack can run on either server; start or stop one instance on its own |
| Git repository (§4) | Project root and `.gitignore` | Repository with `.env` excluded |
| Deployment record | `docs/DEPLOYMENT_EVIDENCE.md` | Server addresses and verified results |

## Useful commands

Run from `deploy/portable` on the server that hosts the stack.

```bash
./wams.sh report ps
./wams.sh report logs
./wams.sh report up 2            # second report instance
./wams.sh report down 2          # failover test

docker ps --format 'table {{.Names}}\t{{.Status}}'
curl -s http://192.168.56.11:18500/v1/catalog/services
curl -s 'http://192.168.56.11:18500/v1/health/state/critical'
docker exec wams-rabbitmq-rabbitmq-1 rabbitmqctl list_queues name messages consumers
```
