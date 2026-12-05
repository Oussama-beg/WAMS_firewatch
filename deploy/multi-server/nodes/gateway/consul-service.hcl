service {
  name = "wamsfirewatch-api-gateway"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-api.rule=PathPrefix(`/api`) || PathPrefix(`/media-files`) || Path(`/health`)",
    "traefik.http.routers.wamsfirewatch-api.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-api.priority=100",
    "traefik.http.routers.wamsfirewatch-api.service=wamsfirewatch-api-gateway",
    "traefik.http.services.wamsfirewatch-api-gateway.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
