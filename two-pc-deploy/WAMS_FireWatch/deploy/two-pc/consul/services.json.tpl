{
  "services": [
    {
      "id": "wamsfirewatch-web-ui",
      "name": "wamsfirewatch-web-ui",
      "address": "web-ui",
      "port": 8000,
      "tags": [
        "wamsfirewatch",
        "traefik.enable=true",
        "traefik.http.routers.wamsfirewatch-web-ui.rule=PathPrefix(`/`)",
        "traefik.http.routers.wamsfirewatch-web-ui.entrypoints=web",
        "traefik.http.routers.wamsfirewatch-web-ui.priority=1",
        "traefik.http.services.wamsfirewatch-web-ui.loadbalancer.server.port=8000"
      ],
      "check": { "http": "http://web-ui:8000/", "interval": "15s", "timeout": "5s" }
    },
    {
      "id": "wamsfirewatch-api-gateway",
      "name": "wamsfirewatch-api-gateway",
      "address": "api-gateway",
      "port": 8000,
      "tags": [
        "wamsfirewatch",
        "traefik.enable=true",
        "traefik.http.routers.wamsfirewatch-api.rule=PathPrefix(`/api`) || PathPrefix(`/media-files`) || Path(`/health`)",
        "traefik.http.routers.wamsfirewatch-api.entrypoints=web",
        "traefik.http.routers.wamsfirewatch-api.priority=100",
        "traefik.http.services.wamsfirewatch-api.loadbalancer.server.port=8000"
      ],
      "check": { "http": "http://api-gateway:8000/health", "interval": "10s", "timeout": "3s" }
    },
    {
      "id": "wamsfirewatch-auth-service",
      "name": "wamsfirewatch-auth-service",
      "address": "${PCA_IP}",
      "port": 18111,
      "tags": ["wamsfirewatch", "django", "auth", "pc-a"],
      "check": { "http": "http://${PCA_IP}:18111/health", "interval": "10s", "timeout": "3s" }
    },
    {
      "id": "wamsfirewatch-report-service",
      "name": "wamsfirewatch-report-service",
      "address": "${PCB_IP}",
      "port": 18112,
      "tags": ["wamsfirewatch", "django", "report", "pc-b"],
      "check": { "http": "http://${PCB_IP}:18112/health", "interval": "10s", "timeout": "3s" }
    },
    {
      "id": "wamsfirewatch-geolocation-service",
      "name": "wamsfirewatch-geolocation-service",
      "address": "${PCB_IP}",
      "port": 18113,
      "tags": ["wamsfirewatch", "django", "geolocation", "pc-b"],
      "check": { "http": "http://${PCB_IP}:18113/health", "interval": "10s", "timeout": "3s" }
    },
    {
      "id": "wamsfirewatch-media-service",
      "name": "wamsfirewatch-media-service",
      "address": "${PCB_IP}",
      "port": 18114,
      "tags": ["wamsfirewatch", "django", "media", "pc-b"],
      "check": { "http": "http://${PCB_IP}:18114/health", "interval": "10s", "timeout": "3s" }
    },
    {
      "id": "wamsfirewatch-notification-service",
      "name": "wamsfirewatch-notification-service",
      "address": "${PCB_IP}",
      "port": 18115,
      "tags": ["wamsfirewatch", "django", "notification", "pc-b"],
      "check": { "http": "http://${PCB_IP}:18115/health", "interval": "10s", "timeout": "3s" }
    }
  ]
}
