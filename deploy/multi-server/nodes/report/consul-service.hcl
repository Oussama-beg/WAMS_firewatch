service {
  name = "wamsfirewatch-report-service"
  id = "wamsfirewatch-report-service-instance-1"
  address = "REPLACE_WITH_NODE_IP"
  port = 18112
  tags = ["wamsfirewatch", "django", "report"]
  check {
    id = "wamsfirewatch-report-service-http-check"
    http = "http://REPLACE_WITH_NODE_IP:18112/health"
    interval = "10s"
    timeout = "3s"
  }
}
