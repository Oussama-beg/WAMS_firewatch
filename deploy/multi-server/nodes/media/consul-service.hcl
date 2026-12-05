service {
  name = "wamsfirewatch-media-service"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "django",
    "media",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-media-internal.rule=PathPrefix(`/__internal/media`)",
    "traefik.http.routers.wamsfirewatch-media-internal.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-media-internal.priority=50",
    "traefik.http.routers.wamsfirewatch-media-internal.service=wamsfirewatch-media-service",
    "traefik.http.routers.wamsfirewatch-media-internal.middlewares=wamsfirewatch-media-strip",
    "traefik.http.middlewares.wamsfirewatch-media-strip.stripprefix.prefixes=/__internal/media",
    "traefik.http.services.wamsfirewatch-media-service.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
