output "transit_gateway_id" { value = aws_ec2_transit_gateway.lab.id }
output "route_table_ids" { value = { for k, v in aws_ec2_transit_gateway_route_table.lab : k => v.id } }
output "instance_ids" { value = { for k, v in aws_instance.lab : k => v.id } }
output "attachment_ids" { value = { for k, v in aws_ec2_transit_gateway_vpc_attachment.lab : k => v.id } }
output "vpc_route_table_ids" { value = { for k, v in aws_route_table.lab : k => v.id } }
output "security_group_ids" { value = { for k, v in aws_security_group.lab : k => v.id } }
output "region" { value = var.region }
