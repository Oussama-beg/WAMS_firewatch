# Multi-server deployment evidence to collect

The WAMS PDF (§2.7, p.1 and §4, p.2) requires each microservice on a distinct server and proof of that deployment.

For each server, capture:

- Hostname and OS: `hostnamectl` and `hostname -I`
- Running containers/processes: `docker compose ps` or `systemctl status ...`
- Service health endpoint response
- Consul agent membership and registered service with passing health check
- Firewall rules showing only required ports are reachable

For the control-plane server, capture:

- PostgreSQL health and the five WAMS database names
- RabbitMQ queue `notifications.report-created`
- Consul UI showing backend nodes/services
- Traefik dashboard showing API/Django UI routers and healthy backends

Suggested evidence table:

| Host | Private IP | Workload | Health URL | Consul status | Screenshot |
|---|---|---|---|---|---|
| Control plane | Fill in | PostgreSQL, RabbitMQ, Consul, Traefik | N/A | N/A | Pending |
| Auth node | Fill in | Auth Service | `http://IP:18111/health` | Pending | Pending |
| Report node | Fill in | Report Service | `http://IP:18112/health` | Pending | Pending |
| Geolocation node | Fill in | Geolocation Service | `http://IP:18113/health` | Pending | Pending |
| Media node | Fill in | Media Service | `http://IP:18114/health` | Pending | Pending |
| Notification node | Fill in | Notification Service + Worker | `http://IP:18115/health` | Pending | Pending |
| API Gateway node | Fill in | API Gateway | `http://IP:18000/health` | Pending | Pending |

Use actual addresses and screenshots only. Do not fabricate deployment evidence.
