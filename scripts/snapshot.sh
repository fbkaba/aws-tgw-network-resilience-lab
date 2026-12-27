#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
date -u +%FT%TZ
for rt in "$SPOKES_RT" "$SHARED_RT"; do
  aws ec2 get-transit-gateway-route-table-associations --transit-gateway-route-table-id "$rt"
  aws ec2 get-transit-gateway-route-table-propagations --transit-gateway-route-table-id "$rt"
  aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id "$rt" --filters Name=state,Values=active,blackhole
 done
mapfile -t rts < <(terraform -chdir=terraform output -json vpc_route_table_ids | jq -r '.[]')
aws ec2 describe-route-tables --route-table-ids "${rts[@]}"
