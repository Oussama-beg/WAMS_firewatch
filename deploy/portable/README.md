# Portable deployment: any service on any VM

Every component is its own compose stack. Nothing is tied to a particular server: a stack only
needs the shared `.env` and its own `NODE_IP`. Put any stack on any VM, and move it later by
running it on another VM.

## How it fits together

- **Consul** is the registry. Each service stack has a small `consul-register` container that
  registers the service (address `NODE_IP:HOST_PORT`, HTTP health check, Traefik tags) and removes
  it when the stack stops. Nothing is hard-coded about where a service runs.
- **Traefik** reads the Consul catalog and builds its routes from the service tags.
  - Public entrypoint `:18080`: `/` goes to the web UI, `/api`, `/media-files` and `/health` go to the gateway.
  - Internal entrypoint `:18082`: `/svc/auth`, `/svc/report`, `/svc/geolocation`, `/svc/media`,
    `/svc/notification`, `/svc/gateway`. The gateway, geolocation and notification services call each
    other through these routes, so every service-to-service call is discovered through Consul and
    load balanced by Traefik. The routes are limited to private networks (`INTERNAL_CIDRS`) and
    each service still checks its internal token.
  - Services with several instances (same Consul name) are load balanced automatically; unhealthy
    instances are dropped by both Consul and Traefik health checks.

## Suggested layout for two VMs

| VM-A (more RAM) | VM-B |
|---|---|
| consul, traefik, postgres, rabbitmq | report (instance 1) |
| auth, gateway, web-ui | geolocation, media, notification |
| report (instance 2) | |

Any other split works the same way.

## Steps

On **each** VM: install Docker, copy the repo, then

```bash
cd deploy/portable
cp .env.example .env     # edit: NODE_IP = this VM; the *_IP/HOST values and secrets identical on both VMs
```

VM-A (infrastructure first, then services; wait for each to be healthy):

```bash
./wams.sh consul up
./wams.sh postgres up
./wams.sh rabbitmq up
./wams.sh traefik up
./wams.sh auth up
./wams.sh gateway up
./wams.sh web-ui up
./wams.sh report up 2        # second report instance, listens on :18122
```

VM-B:

```bash
./wams.sh report up          # first report instance, listens on :18112 (runs the migrations)
./wams.sh geolocation up
./wams.sh media up
./wams.sh notification up
```

Start the first report instance before the second: only the first runs migrations.
Stop a stack with `./wams.sh <stack> down [instance]`. Use `ps` or `logs` instead of `up` to inspect it.

## Checks (for the report screenshots)

- Consul UI `http://<CONSUL_IP>:18500`: every service listed and passing; `wams-report` shows **two** instances on two addresses.
- Traefik dashboard `http://<TRAEFIK_IP>:18081` > HTTP > Services: `wams-report@consulcatalog` shows **two servers**; routers `wams-*-svc` exist for every service, plus `wams-api` and `wams-ui`.
- Load balancing: `./wams.sh report logs` on both VMs while using the app: requests alternate between the two instances.
- Failover: `./wams.sh report down 2`, the instance disappears from Consul and Traefik within seconds and the app keeps working; start it again and it returns.
- App: open `http://<TRAEFIK_IP>:18080`.

## Notes

- Set real values for the secrets in `.env`; the same values must be used on all VMs.
- The existing `deploy/two-pc` and `deploy/multi-server` layouts are unchanged.
