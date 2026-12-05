# Deprecated and intentionally unused.
# Run exactly one Consul agent per Docker host:
# - VM-A uses the Consul server in control-plane.compose.yml.
# - Other VMs use deploy/multi-server/host-agent.
# Individual application services must not start their own Consul agent.
