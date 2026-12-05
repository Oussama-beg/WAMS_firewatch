service {
  name = "wamsfirewatch-geolocation-service"
  id = "wamsfirewatch-geolocation-service-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18113
  tags = ["wamsfirewatch", "django", "geolocation"]
  check {
    id = "wamsfirewatch-geolocation-service-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18113/health"
    interval = "10s"
    timeout = "3s"
  }
}
