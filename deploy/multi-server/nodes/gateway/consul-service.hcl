service {
  name = "wamsfirewatch-api-gateway"
  id = "wamsfirewatch-api-gateway-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18000
  tags = [
    "wamsfirewatch",
    "traefik.enable=true",
    "traefik.http.routers.wamsfirewatch-api.rule=PathPrefix(`/api`) || PathPrefix(`/media-files`) || Path(`/health`)",
    "traefik.http.routers.wamsfirewatch-api.entrypoints=web",
    "traefik.http.routers.wamsfirewatch-api.priority=100",
    "traefik.http.services.wamsfirewatch-api.loadbalancer.server.port=18000"
  ]
  check {
    id = "wamsfirewatch-api-gateway-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18000/health"
    interval = "10s"
    timeout = "3s"
  }
}
