datacenter = "wamsfirewatch-dc1"
data_dir = "/consul/data"
server = false
node_name = "wamsfirewatch-notification-node"
bind_addr = "0.0.0.0"
advertise_addr = "REPLACE_WITH_NODE_IP"
client_addr = "127.0.0.1"
retry_join = ["REPLACE_WITH_CONTROL_PLANE_IP"]
ports {
  http = 8500
}
