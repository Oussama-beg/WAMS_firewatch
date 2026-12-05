service {
  name = "wamsfirewatch-notification-service"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "django",
    "notification",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-notification-internal.rule=PathPrefix(`/__internal/notification`)",
    "traefik.http.routers.wamsfirewatch-notification-internal.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-notification-internal.priority=50",
    "traefik.http.routers.wamsfirewatch-notification-internal.service=wamsfirewatch-notification-service",
    "traefik.http.routers.wamsfirewatch-notification-internal.middlewares=wamsfirewatch-notification-strip",
    "traefik.http.middlewares.wamsfirewatch-notification-strip.stripprefix.prefixes=/__internal/notification",
    "traefik.http.services.wamsfirewatch-notification-service.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
