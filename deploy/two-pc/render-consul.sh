#!/usr/bin/env bash
# Run on the Fedora PC (PC A) from deploy/two-pc: renders the Consul service catalog with the real IPs.
set -euo pipefail
cd "$(dirname "$0")"
set -a; source .env; set +a
sed -e "s/\${PCA_IP}/${PCA_IP}/g" -e "s/\${PCB_IP}/${PCB_IP}/g" consul/services.json.tpl > consul/services.json
echo "Rendered consul/services.json (PC A=$PCA_IP, PC B=$PCB_IP)"
