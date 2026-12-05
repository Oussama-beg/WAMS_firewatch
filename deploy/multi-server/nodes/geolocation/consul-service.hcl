service {
  name = "wamsfirewatch-geolocation-service"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "django",
    "geolocation",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-geolocation-internal.rule=PathPrefix(`/__internal/geo`)",
    "traefik.http.routers.wamsfirewatch-geolocation-internal.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-geolocation-internal.priority=50",
    "traefik.http.routers.wamsfirewatch-geolocation-internal.service=wamsfirewatch-geolocation-service",
    "traefik.http.routers.wamsfirewatch-geolocation-internal.middlewares=wamsfirewatch-geo-strip",
    "traefik.http.middlewares.wamsfirewatch-geo-strip.stripprefix.prefixes=/__internal/geo",
    "traefik.http.services.wamsfirewatch-geolocation-service.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
