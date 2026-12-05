# Deployment Evidence — WAMS 2026

Validated on 2026-12-05. Two Debian 13 virtual servers (VirtualBox) on a host-only network 192.168.56.0/24, deployed with `deploy/two-pc`.

## Servers

| Server | Address | Containers | Workload | Health URLs |
|---|---|---|---|---|
| vm-a | 192.168.56.11 | 7 | PostgreSQL, RabbitMQ, Consul server, Traefik, web-ui, Auth Service, API Gateway | `:18000/health`, `:18111/health` |
| vm-b | 192.168.56.12 | 5 | Report, Geolocation, Media, Notification Service, Notification Worker | `:18112/health` to `:18115/health` |

## Verified results

| Check | Command / action | Result |
|---|---|---|
| Distinct servers | `hostname`, `hostname -I`, `docker compose ps` on each server | vm-a and vm-b with different addresses; all services with health checks healthy |
| Consul | UI at `http://192.168.56.11:18500` and `curl /v1/health/state/critical` | Every FireWatch service registered and passing; the critical list is empty (`[]`) |
| Traefik | Dashboard at `http://192.168.56.11:18081` | Routers `wamsfirewatch-api` (priority 100) and `wamsfirewatch-web-ui` (priority 1) from the Consul catalog; one healthy server each |
| RabbitMQ | `rabbitmqctl list_queues name messages consumers` | `notifications.report-created`, 0 messages, 1 consumer |
| Asynchronous flow | Create a report next to a user with nearby alerts enabled | 1 event published and 1 acknowledged; notification stored for the nearby user and shown in the UI |
| Authentication | Call `/api/notifications/` without a token | HTTP 401 "Sign in is required" |
| Roles | Call `/api/admin/users/` with a regular user's token | HTTP 403 "Authority access required" |
| CRUD | Create, read, update and delete a report | All four operations work |
| Media upload | Upload an image for a report | The upload works |

## Commands used

```bash
# vm-a
./render-consul.sh
docker compose -f pc-a/docker-compose.yml --env-file .env up -d --build
# vm-b
docker compose -f pc-b/docker-compose.yml --env-file .env up -d --build
# checks
curl -s http://localhost:18500/v1/health/state/critical
docker compose -f pc-a/docker-compose.yml --env-file .env exec rabbitmq rabbitmqctl list_queues name messages consumers
```
