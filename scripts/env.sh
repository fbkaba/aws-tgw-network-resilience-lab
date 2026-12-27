# Source from repository root.
export AWS_REGION=$(terraform -chdir=terraform output -raw region)
export AWS_DEFAULT_REGION="$AWS_REGION"
export TGW=$(terraform -chdir=terraform output -raw transit_gateway_id)
export SPOKES_RT=$(terraform -chdir=terraform output -json route_table_ids | jq -er .spokes)
export SHARED_RT=$(terraform -chdir=terraform output -json route_table_ids | jq -er .shared)
export PROD_ATTACHMENT=$(terraform -chdir=terraform output -json attachment_ids | jq -er .prod)
export DEV_ATTACHMENT=$(terraform -chdir=terraform output -json attachment_ids | jq -er .dev)
export ONPREM_RT=$(terraform -chdir=terraform output -json vpc_route_table_ids | jq -er .onprem)
export ONPREM_SG=$(terraform -chdir=terraform output -json security_group_ids | jq -er .onprem)
