service {
  name = "wamsfirewatch-notification-service"
  id = "wamsfirewatch-notification-service-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18115
  tags = ["wamsfirewatch", "django", "notification"]
  check {
    id = "wamsfirewatch-notification-service-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18115/health"
    interval = "10s"
    timeout = "3s"
  }
}
