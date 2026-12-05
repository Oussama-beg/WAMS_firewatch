service {
  name = "wamsfirewatch-auth-service"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "django",
    "auth",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-auth-internal.rule=PathPrefix(`/__internal/auth`)",
    "traefik.http.routers.wamsfirewatch-auth-internal.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-auth-internal.priority=50",
    "traefik.http.routers.wamsfirewatch-auth-internal.service=wamsfirewatch-auth-service",
    "traefik.http.routers.wamsfirewatch-auth-internal.middlewares=wamsfirewatch-auth-strip",
    "traefik.http.middlewares.wamsfirewatch-auth-strip.stripprefix.prefixes=/__internal/auth",
    "traefik.http.services.wamsfirewatch-auth-service.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
