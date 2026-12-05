service {
  name = "wamsfirewatch-auth-service"
  id = "wamsfirewatch-auth-service-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18111
  tags = ["wamsfirewatch", "django", "auth"]
  check {
    id = "wamsfirewatch-auth-service-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18111/health"
    interval = "10s"
    timeout = "3s"
  }
}
