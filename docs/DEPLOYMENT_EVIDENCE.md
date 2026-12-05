# Deployment Validation Status — WAMS 2026

## Supported deployment protocol

The project now has one supported application deployment protocol: independent per-service Compose projects under `deploy/multi-server/nodes/`. A service instance can be deployed or stopped without deploying or stopping the other application services. Any combination of services can be placed on any Docker host. Multiple instances can be registered under the same Consul service name for Traefik load balancing.

Shared infrastructure is separate: `deploy/multi-server/control-plane.compose.yml` provides PostgreSQL, RabbitMQ, the Consul server and Traefik. Additional Docker hosts run one Consul client agent using `deploy/multi-server/host-agent/`.

## Validation status

The deployment files and scripts have been prepared and statically checked for configuration/syntax consistency. The flexible multi-host deployment has **not yet been confirmed by a complete live deployment on two VMs** in this project package. Therefore, do not present VM-to-VM routing, service health registration, or Traefik load balancing as runtime-verified until the checks below have been performed.

## Required live checks

| Check | How to verify | Expected result |
|---|---|---|
| Independent deployment | Deploy one service from its own `nodes/<service>/` directory | Only that service's Compose project is started |
| Flexible placement | Deploy different services on different hosts, then swap placement | Both placements work without editing Compose files |
| Consul registration | Query `/v1/catalog/services` and `/v1/health/service/<service-name>` | Each instance is registered with its host IP, port and passing health check |
| Traefik routing | Open the relevant route and inspect the Traefik dashboard/logs | Requests reach the intended service |
| Load balancing | Run at least two instances of the same HTTP service on different hosts and send repeated requests | Traefik lists both healthy backends and distributes requests between them |
| RabbitMQ workflow | Create a report and inspect queue/worker activity | The event is consumed and the expected notification is created |

Record actual host IPs, commands, timestamps and observed results here after the live test.
