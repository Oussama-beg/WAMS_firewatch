service {
  name = "wamsfirewatch-web-ui"
  id = "__SERVICE_ID__"
  address = "__NODE_IP__"
  port = __SERVICE_HOST_PORT__
  tags = [
    "wamsfirewatch",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-web-ui.rule=PathPrefix(`/`)",
    "traefik.http.routers.wamsfirewatch-web-ui.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-web-ui.priority=1",
    "traefik.http.routers.wamsfirewatch-web-ui.service=wamsfirewatch-web-ui",
    "traefik.http.services.wamsfirewatch-web-ui.loadbalancer.server.port=__SERVICE_HOST_PORT__"
  ]
  check {
    id = "__SERVICE_ID__-health"
    http = "http://__NODE_IP__:__SERVICE_HOST_PORT____HEALTH_PATH__"
    interval = "10s"
    timeout = "3s"
    deregister_critical_service_after = "1m"
  }
}
