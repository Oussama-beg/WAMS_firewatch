# Deployment Evidence — WAMS 2026

Validated on 2026-12-05 with the `deploy/portable` layout. Two Debian 13 virtual servers (VirtualBox) on a host-only network 192.168.56.0/24. Each component is its own Compose stack started with `./wams.sh <stack> up`.

## Servers

| Server | Address | Containers | Stacks |
|---|---|---|---|
| vm-a | 192.168.56.11 | 12 | consul, traefik, postgres, rabbitmq, auth, gateway, web-ui, report (instance 2) |
| vm-b | 192.168.56.12 | 9 | report (instance 1), geolocation, media, notification (service and worker) |

Each service stack also runs a `consul-register` container that registers the service in Consul.

| Stack | Server | Port | Consul name |
|---|---|---|---|
| auth | vm-a | 18111 | wams-auth |
| gateway | vm-a | 18000 | wams-api-gateway |
| web-ui | vm-a | 18001 | wams-web-ui |
| report, instance 2 | vm-a | 18122 | wams-report |
| report, instance 1 | vm-b | 18112 | wams-report |
| geolocation | vm-b | 18113 | wams-geolocation |
| media | vm-b | 18114 | wams-media |
| notification | vm-b | 18115 | wams-notification |

Shared components on vm-a: Consul 18500, Traefik 18080 (public), 18082 (internal), 18081 (dashboard), PostgreSQL 15432, RabbitMQ 5673 (management 15673).

## Verified results

| Check | Action | Result |
|---|---|---|
| Distinct servers | `hostname`, `hostname -I`, `docker ps` on each server | vm-a and vm-b with different addresses; every service with a health check is healthy |
| Consul | Services page of the Consul UI | wams-api-gateway, wams-auth, wams-geolocation, wams-media, wams-notification, wams-report and wams-web-ui registered and passing; wams-report has two instances |
| Traefik routers | Dashboard, HTTP routers | Public routers `wams-api` (priority 100) and `wams-ui` (priority 1); an internal `/svc/<service>` router for every service |
| Load balancing | Dashboard, HTTP services | `wams-report` lists two healthy servers (192.168.56.11:18122 and 192.168.56.12:18112); the other services list one |
| Failover | Stop the second report instance | Consul lists one `wams-report` instance and the application keeps serving the report feed |
| CRUD | Create, read, update and delete a report | All four operations work |
| Media upload | Upload an image with a report | The upload works |
| Asynchronous flow | `rabbitmqctl list_queues name messages consumers`; create a report near a user with alerts enabled | `notifications.report-created`: 0 messages, 1 consumer; the nearby user receives the notification |
| Authentication | `GET /api/notifications/` without a token | HTTP 401 "Sign in is required" |
| Roles | `GET /api/admin/users/` with a regular user's token | HTTP 403 "Authority access required" |

## Commands used

```bash
# vm-a
./wams.sh consul up; ./wams.sh postgres up; ./wams.sh rabbitmq up; ./wams.sh traefik up
./wams.sh auth up; ./wams.sh gateway up; ./wams.sh web-ui up
./wams.sh report up 2
# vm-b
./wams.sh report up; ./wams.sh geolocation up; ./wams.sh media up; ./wams.sh notification up
# checks
docker ps --format 'table {{.Names}}\t{{.Status}}'
docker exec wams-rabbitmq-rabbitmq-1 rabbitmqctl list_queues name messages consumers
./wams.sh report down 2        # failover test
```
