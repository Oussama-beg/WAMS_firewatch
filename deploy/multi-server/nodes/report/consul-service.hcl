service {
  name = "wamsfirewatch-report-service"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "django",
    "report",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-report-internal.rule=PathPrefix(`/__internal/report`)",
    "traefik.http.routers.wamsfirewatch-report-internal.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-report-internal.priority=50",
    "traefik.http.routers.wamsfirewatch-report-internal.service=wamsfirewatch-report-service",
    "traefik.http.routers.wamsfirewatch-report-internal.middlewares=wamsfirewatch-report-strip",
    "traefik.http.middlewares.wamsfirewatch-report-strip.stripprefix.prefixes=/__internal/report",
    "traefik.http.services.wamsfirewatch-report-service.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
