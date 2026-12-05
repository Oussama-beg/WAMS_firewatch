service {
  name = "wamsfirewatch-media-service"
  id = "wamsfirewatch-media-service-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18114
  tags = ["wamsfirewatch", "django", "media"]
  check {
    id = "wamsfirewatch-media-service-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18114/health"
    interval = "10s"
    timeout = "3s"
  }
}
