# Teacher Demo Index — WAMS 2026

Use this as the quick navigation sheet during the presentation. The official assignment references are in `Projet_WAMS_2026` §§2–4.

| Requirement | Where to open in the source | What to show |
|---|---|---|
| REST business API (§2.1) | `api_gateway/core/views.py`; `report_service/core/views.py`; `geolocation_service/core/views.py`; `media_service/core/views.py` | Report create/list/detail/update/delete, comments, votes, upload and nearby endpoints |
| Authentication + roles (§2.2) | `auth_service/core/views.py`; `auth_service/core/models.py`; `auth_service/core/admin.py` | Token from login, profile endpoint, normal-user vs authority vs administrator permissions |
| Web UI/UX (§2.3) | `web_ui/core/views.py`; `web_ui/templates/core/`; `web_ui/static/core/site.css` | Login, report feed, report submission and dashboard |
| RabbitMQ async flow (§2.4) | `report_service/core/events.py`; `notification_service/core/worker.py` | `report.created` event, durable queue and worker-created nearby notifications |
| Consul registry (§2.5) | `deploy/consul/local-services.json`; `deploy/multi-server/nodes/*/consul-service.hcl`; `consul-client.hcl` | Registered service instances and passing health checks |
| Traefik proxy/load balancer (§2.6) | `docker-compose.yml`; `deploy/multi-server/consul/control-plane-services.json`; gateway `consul-service.hcl` | Django UI and API routes through Traefik; API router has higher priority than Django UI router |
| Multi-server deployment (§2.7) | `deploy/multi-server/control-plane.compose.yml`; `deploy/multi-server/nodes/{auth,report,geolocation,media,notification,gateway}/` | Each service on a distinct node; show hostnames/IPs and Consul checks |
| Git repository (§4) | Project root + `.gitignore` | New WAMS repository with `.env` excluded |
| Technical report PDF (§4) | `docs/WAMS_REQUIREMENTS_TRACEABILITY.md` | Use this as the source outline; add actual diagrams, test results, group info and export to PDF |
| Presentation/live demo (§4) | `docs/DEMO_CHECKLIST.md` | Follow the sequence and show real running services |
| Multi-server proof (§4) | `docs/DEPLOYMENT_EVIDENCE.md` | Fill with actual host IPs, health results and screenshots |

## Local Docker demo commands

```bash
cp .env.example .env
docker compose -p wamsfirewatch up -d --build --remove-orphans
docker compose -p wamsfirewatch ps
docker compose -p wamsfirewatch logs -f notification-worker
```

```bash
# Inspect RabbitMQ queue and consumer count
docker compose -p wamsfirewatch exec rabbitmq rabbitmqctl list_queues name messages consumers

# Inspect Consul registered services
curl http://localhost:18500/v1/catalog/services

# Health endpoints
curl http://localhost:18080/health
curl http://localhost:18111/health
curl http://localhost:18112/health
curl http://localhost:18113/health
curl http://localhost:18114/health
curl http://localhost:18115/health
```

## Important distinction for the teacher

The single-machine Compose setup demonstrates separate containers and service-to-service networking. The assignment's multi-server criterion is only satisfied after the node configurations are deployed on separate physical machines or VMs and the evidence in `DEPLOYMENT_EVIDENCE.md` is filled with actual results.

## Additional components pictured on PDF page 3 (not mandatory minimums)

- PostgreSQL replication: **not implemented**.
- Distributed cache (e.g. Redis): **not implemented**.
- Prometheus + Grafana metrics: **not implemented**.
- Logstash + Elasticsearch + Kibana logging stack: **not implemented**.

These appear in the illustrative architecture figure on page 3, but the assignment's explicit minimum technical constraints are §2.1–§2.7. Be transparent if asked; do not claim these optional components are present.
