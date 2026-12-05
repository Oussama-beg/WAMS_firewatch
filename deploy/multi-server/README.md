# WAMS FireWatch — two-host Docker deployment
> Alternative layout. The deployment validated for this project is `deploy/portable`.

This deployment package is designed for one or more Docker hosts. Each application service
has its own Compose project and can be placed on either VM. The example addresses are:

- **VM-A / control plane:** `192.168.56.11`
- **VM-B / application host:** `192.168.56.12`

Change these addresses in the relevant `.env` files if your network differs.

## Architecture

- VM-A runs PostgreSQL, RabbitMQ, one Consul **server agent**, Traefik, and the Web UI.
- Each additional Docker host runs exactly one Consul **client agent**. VM-A does not run a second client agent.
- Each application service runs in its own Compose project.
- Each service folder contains a `consul-service.hcl` template. Its deploy script fills in the instance IP, published port, unique ID, and health-check URL, then writes the finished definition into the local Consul agent's mounted configuration directory.
- The local Consul agent loads that definition on `consul reload`, registers the service in the Consul catalog, and monitors its health. **The deploy script does not call Consul's service-registration HTTP API.**
- Traefik reads the Consul catalog and routes to healthy instances. Multiple instances registered under the same service name are load-balanced by Traefik.
- The Notification Worker is a background process and is not registered as an HTTP service.

There is one Consul agent per Docker host, not one per microservice.

## 1. Prepare the project on both VMs

Copy the complete `WAMS_FireWatch` directory to both VMs, keeping the directory structure intact. The service Compose files build images from source folders elsewhere in this project.

Install Docker Engine and the Docker Compose plugin on both VMs.

## 2. Start the control plane on VM-A

On VM-A:

```bash
cd ~/WAMS_FireWatch/deploy/multi-server
cp .env.example .env
```

Edit `.env` and set:

- `CONTROL_PLANE_IP=192.168.56.11`
- A strong `POSTGRES_PASSWORD`
- A strong, URL-safe `RABBITMQ_PASSWORD`

Start the infrastructure:

```bash
docker compose --env-file .env -f control-plane.compose.yml up -d
docker compose --env-file .env -f control-plane.compose.yml ps
```

The Web UI is included in the control-plane Compose project and is registered from `consul/control-plane-services.json`.

The control plane publishes:

| Component | VM-A port |
|---|---:|
| PostgreSQL | 15432 |
| RabbitMQ | 5673 |
| RabbitMQ management | 15673 |
| Consul HTTP API/UI | 18500 |
| Traefik HTTP | 18080 |
| Traefik dashboard | 18081 |

The Consul server mounts the complete `consul/` directory as its configuration directory. This is important: generated service definitions are written into that directory and loaded by the existing server agent.

If you are updating an already-running deployment with this package, recreate only the Consul container once so it receives the new directory mount:

```bash
docker compose --env-file .env -f control-plane.compose.yml up -d --force-recreate consul
```

This does not delete the Consul data volume.

## 3. Start one Consul client on VM-B

On VM-B:

```bash
cd ~/WAMS_FireWatch/deploy/multi-server/host-agent
cp .env.example .env
```

The example `.env` already contains the VM-B and VM-A addresses. Confirm:

```text
NODE_IP=192.168.56.12
CONTROL_PLANE_IP=192.168.56.11
CONSUL_NODE_NAME=wamsfirewatch-vm-b
```

Start the agent:

```bash
./start.sh
docker exec wamsfirewatch-consul-client consul members
```

The output should show VM-A as a `server` and VM-B as a `client`, both `alive`.

The client agent mounts the same project's `consul/` directory. Service definitions created by deploy scripts on VM-B are therefore loaded by this one client agent.

Do not start another Consul agent from an application service Compose file.

## 4. Configure and deploy application services

Each service has its own folder under `nodes/`:

| Folder | Service | Default host port |
|---|---|---:|
| `auth` | Authentication | 18111 |
| `report` | Report | 18112 |
| `geolocation` | Geolocation | 18113 |
| `media` | Media | 18114 |
| `notification` | Notification | 18115 |
| `gateway` | API Gateway | 18000 |
| `web-ui` | Web UI | 18020 |
| `notification-worker` | Background worker | — |

For each service you want on a VM, open its folder and create its environment file:

```bash
cd ~/WAMS_FireWatch/deploy/multi-server/nodes/auth
cp .env.example .env
```

Set the values for the VM where that service will run:

- `NODE_IP`: that VM's host-only/LAN IP.
- `CONTROL_PLANE_IP`: `192.168.56.11` in this example.
- `SERVICE_HOST_PORT`: the host port for this instance.
- `COMPOSE_PROJECT_NAME`: unique for each instance.
- Database, RabbitMQ, and shared token values must match the control-plane configuration.
- Downstream service URLs should point to the Traefik routes shown below.

For a service on VM-A, the deploy script automatically finds the local Consul server agent. For a service on VM-B, it finds the local Consul client agent. If you gave your Consul container a custom name, set `CONSUL_CONTAINER_NAME` in that service's `.env`.

Then deploy:

```bash
./deploy.sh
```

The script:
1. Builds and starts only that service's Compose project.
2. Waits for the service's HTTP health endpoint.
3. Renders the service's `consul-service.hcl` template with the actual IP, port, and instance ID.
4. Places the generated HCL file in the local Consul agent's configuration directory.
5. Runs `consul reload` inside the existing local agent.
6. Waits for the service name to appear in the Consul catalog.

To stop the service and remove its Consul definition:

```bash
./stop.sh
```

This removes the generated HCL file, reloads the local agent, and stops that service's Compose project.

The Notification Worker has no HTTP service definition. Use its `./deploy.sh` and `./stop.sh` in the same way as its own Compose project; it does not register with Consul. The Web UI already runs as part of the control plane by default; `nodes/web-ui` is available if you want to deploy an additional Web UI instance on another host.

## 5. Example placement for the two VMs

A reasonable starting arrangement is:

**VM-A — `192.168.56.11`**
- Control plane: PostgreSQL, RabbitMQ, Consul server, Traefik, Web UI
- Authentication
- API Gateway
- Web UI

**VM-B — `192.168.56.12`**
- One Consul client agent
- Report
- Geolocation
- Media
- Notification
- Notification Worker

This is only an example. You can move any application service to the other VM by changing that service's `.env` values. The control plane remains on VM-A.

## 6. Traefik routes and service discovery

The Consul service templates attach Traefik tags to each HTTP service:

| Incoming path | Consul service | Path sent to application |
|---|---|---|
| `/` | `wamsfirewatch-web-ui` | unchanged |
| `/api`, `/media-files`, `/health` | `wamsfirewatch-api-gateway` | unchanged |
| `/__internal/auth/...` | `wamsfirewatch-auth-service` | `/...` |
| `/__internal/report/...` | `wamsfirewatch-report-service` | `/...` |
| `/__internal/geo/...` | `wamsfirewatch-geolocation-service` | `/...` |
| `/__internal/media/...` | `wamsfirewatch-media-service` | `/...` |
| `/__internal/notification/...` | `wamsfirewatch-notification-service` | `/...` |

The API Gateway, Geolocation Service, Notification Service, and Notification Worker use the
Traefik URLs in their `.env` files for downstream HTTP calls. This allows those calls to use
the same Consul-discovered routes instead of hardcoding a specific application host.

The internal routes still require the configured `X-Internal-Token`. A private path prefix is
not an authentication mechanism.

## 7. Demonstrate Traefik load balancing

The Report Service is the example for load balancing.

Deploy one Report instance, for example on VM-B with:

```text
NODE_IP=192.168.56.12
SERVICE_HOST_PORT=18112
COMPOSE_PROJECT_NAME=wamsfirewatch-report-b1
```

Deploy a second instance of the same service on VM-A with:

```text
NODE_IP=192.168.56.11
SERVICE_HOST_PORT=18122
COMPOSE_PROJECT_NAME=wamsfirewatch-report-a2
SERVICE_ID=wamsfirewatch-report-service-vm-a-18122
```

Both instances use the same Consul service name, `wamsfirewatch-report-service`, but have
different instance IDs, IP addresses, and ports. Their local Consul agents load their own
service definition files and register both healthy instances in the same catalog.

The API Gateway's `REPORT_SERVICE_URL` should be:

```text
http://192.168.56.11:18080/__internal/report
```

Traefik discovers both healthy Report instances and distributes requests between them. Both
instances must use the same Report database. To inspect the backends, open:

```text
http://192.168.56.11:18081/dashboard/
```

Traefik access logs can be followed on VM-A:

```bash
cd ~/WAMS_FireWatch/deploy/multi-server
docker compose --env-file .env -f control-plane.compose.yml logs -f traefik
```

## 8. Network and storage notes

Allow these ports between the VMs on the private host-only/LAN network:

- Consul gossip: TCP/UDP 8301
- Consul server RPC: TCP 8300
- Consul HTTP API/catalog checks: TCP 18500
- PostgreSQL: TCP 15432
- RabbitMQ: TCP 5673
- Published application ports used by the deployed services

Do not expose the Consul UI/API, database, RabbitMQ, or insecure Traefik dashboard to the public
internet.

All replicas of a database-backed service must use the same database. The Media Service's
Docker named volume is local to its Docker host; it is not automatically shared between VMs.
Configure shared storage before running multiple Media instances across hosts.

Use a URL-safe RabbitMQ password because it is embedded in the AMQP URL. Change all example
secrets and keep the deployment on a trusted private network.

## 9. Useful checks

Consul cluster membership:

```bash
# On VM-A
docker exec "$(docker ps --filter 'label=com.docker.compose.service=consul' --format '{{.Names}}' | head -n1)" consul members

# On VM-B
docker exec wamsfirewatch-consul-client consul members
```

List services known to the Consul catalog:

```bash
curl http://192.168.56.11:18500/v1/catalog/services?pretty
```

Check Report instances and their health:

```bash
curl http://192.168.56.11:18500/v1/health/service/wamsfirewatch-report-service?pretty
```

Open the Traefik dashboard:

```text
http://192.168.56.11:18081/dashboard/
```
