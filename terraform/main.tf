terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = "tgw-resilience-lab" }
  }
}
variable "region" {
  type    = string
  default = "eu-west-1"
}
locals {
  networks = { prod = "10.10", dev = "10.20", onprem = "10.100" }
  spokes   = toset(["prod", "dev"])
}
data "aws_availability_zones" "available" { state = "available" }
data "aws_ssm_parameter" "ami" { name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64" }
resource "aws_vpc" "lab" {
  for_each             = local.networks
  cidr_block           = "${each.value}.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "tgw-${each.key}" }
}
resource "aws_subnet" "lab" {
  for_each          = local.networks
  vpc_id            = aws_vpc.lab[each.key].id
  cidr_block        = "${each.value}.1.0/24"
  availability_zone = data.aws_availability_zones.available.names[0]
}
resource "aws_internet_gateway" "lab" {
  for_each = local.networks
  vpc_id   = aws_vpc.lab[each.key].id
}
resource "aws_route_table" "lab" {
  for_each = local.networks
  vpc_id   = aws_vpc.lab[each.key].id
  tags     = { Name = "${each.key}-vpc-rt" }
}
resource "aws_route_table_association" "lab" {
  for_each       = local.networks
  subnet_id      = aws_subnet.lab[each.key].id
  route_table_id = aws_route_table.lab[each.key].id
}
resource "aws_route" "internet" {
  for_each               = local.networks
  route_table_id         = aws_route_table.lab[each.key].id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.lab[each.key].id
}
resource "aws_ec2_transit_gateway" "lab" {
  description                     = "Network resilience lab"
  default_route_table_association = "disable"
  default_route_table_propagation = "disable"
  tags                            = { Name = "tgw-resilience-lab" }
}
resource "aws_ec2_transit_gateway_vpc_attachment" "lab" {
  for_each                                        = local.networks
  subnet_ids                                      = [aws_subnet.lab[each.key].id]
  transit_gateway_id                              = aws_ec2_transit_gateway.lab.id
  vpc_id                                          = aws_vpc.lab[each.key].id
  transit_gateway_default_route_table_association = false
  transit_gateway_default_route_table_propagation = false
  tags                                            = { Name = "${each.key}-attachment" }
}
resource "aws_ec2_transit_gateway_route_table" "lab" {
  for_each           = toset(["spokes", "shared"])
  transit_gateway_id = aws_ec2_transit_gateway.lab.id
  tags               = { Name = "${each.key}-rt" }
}
resource "aws_ec2_transit_gateway_route_table_association" "lab" {
  for_each                       = local.networks
  transit_gateway_attachment_id  = aws_ec2_transit_gateway_vpc_attachment.lab[each.key].id
  transit_gateway_route_table_id = aws_ec2_transit_gateway_route_table.lab[each.key == "onprem" ? "shared" : "spokes"].id
}
resource "aws_ec2_transit_gateway_route_table_propagation" "lab" {
  for_each                       = local.networks
  transit_gateway_attachment_id  = aws_ec2_transit_gateway_vpc_attachment.lab[each.key].id
  transit_gateway_route_table_id = aws_ec2_transit_gateway_route_table.lab[each.key == "onprem" ? "spokes" : "shared"].id
}
resource "aws_route" "private" {
  for_each               = local.networks
  route_table_id         = aws_route_table.lab[each.key].id
  destination_cidr_block = "10.0.0.0/8"
  transit_gateway_id     = aws_ec2_transit_gateway.lab.id
  depends_on             = [aws_ec2_transit_gateway_vpc_attachment.lab]
}
resource "aws_security_group" "lab" {
  for_each    = local.networks
  name_prefix = "${each.key}-lab-"
  vpc_id      = aws_vpc.lab[each.key].id
}
resource "aws_vpc_security_group_ingress_rule" "icmp" {
  for_each          = local.networks
  security_group_id = aws_security_group.lab[each.key].id
  cidr_ipv4         = "10.0.0.0/8"
  ip_protocol       = "icmp"
  from_port         = -1
  to_port           = -1
}
resource "aws_vpc_security_group_ingress_rule" "http" {
  for_each          = local.networks
  security_group_id = aws_security_group.lab[each.key].id
  cidr_ipv4         = "10.0.0.0/8"
  ip_protocol       = "tcp"
  from_port         = 8080
  to_port           = 8080
}
resource "aws_vpc_security_group_egress_rule" "all" {
  for_each          = local.networks
  security_group_id = aws_security_group.lab[each.key].id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
resource "aws_iam_role" "ssm" {
  name_prefix        = "tgw-lab-ssm-"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }] })
}
resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.ssm.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}
resource "aws_iam_instance_profile" "ssm" {
  name_prefix = "tgw-lab-"
  role        = aws_iam_role.ssm.name
}
resource "aws_instance" "lab" {
  for_each                    = local.networks
  ami                         = data.aws_ssm_parameter.ami.value
  instance_type               = "t3.micro"
  subnet_id                   = aws_subnet.lab[each.key].id
  private_ip                  = "${each.value}.1.10"
  associate_public_ip_address = true
  iam_instance_profile        = aws_iam_instance_profile.ssm.name
  vpc_security_group_ids      = [aws_security_group.lab[each.key].id]
  metadata_options { http_tokens = "required" }
  root_block_device { encrypted = true }
  user_data  = <<-EOF
    #!/bin/bash
    dnf install -y tcpdump || echo "tcpdump installation failed" >&2
    mkdir -p /opt/network-lab
    echo "Hello from ${each.key}" > /opt/network-lab/index.html
    cat > /etc/systemd/system/network-lab.service <<'SERVICE'
    [Unit]
    Description=Network Lab HTTP Server
    After=network.target
    [Service]
    ExecStart=/usr/bin/python3 -m http.server 8080 --directory /opt/network-lab
    Restart=always
    [Install]
    WantedBy=multi-user.target
    SERVICE
    systemctl daemon-reload
    systemctl enable --now network-lab.service
  EOF
  depends_on = [aws_route.internet, aws_route_table_association.lab, aws_iam_role_policy_attachment.ssm]
  tags       = { Name = "${each.key}-test-instance" }
}
