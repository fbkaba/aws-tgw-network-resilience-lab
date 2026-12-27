# AWS Transit Gateway Network Resilience Lab

A reproducible educational sandbox for segmented routing and controlled failure injection. Three VPCs, two TGW route tables, EC2 HTTP endpoints, and SSM administration. The on-premises VPC is simulated; no VPN or BGP is implemented. Single AZ; not production-ready.

## Requirements
Terraform >= 1.6, AWS CLI v2, Bash, jq, dedicated AWS sandbox credentials and permissions for EC2, IAM, SSM and TGW. Session Manager plugin for interactive sessions. Public IPv4 is used for SSM connectivity; no public inbound rules are configured.

## Deploy
```bash
terraform -chdir=terraform init
terraform -chdir=terraform fmt
terraform -chdir=terraform validate
terraform -chdir=terraform plan -out=lab.tfplan
terraform -chdir=terraform apply lab.tfplan
source scripts/env.sh
aws ssm describe-instance-information
bash scripts/test-connectivity.sh baseline
```
Wait for all three instances to be SSM Online and HTTP services ready. See LABS.md for fault injection and recovery. Scripts are untested against AWS; investigate mismatches rather than treating timeouts as proof. Capture raw output locally, sanitize before committing. Do not commit state, credentials or account identifiers.

## Cleanup
Restore manual changes first, then `terraform -chdir=terraform destroy`. Verify TGW, attachments, instances, volumes and VPCs are removed. Stopping EC2 alone does not stop TGW attachment charges. Check regional pricing and billing.

## Status
Draft starter kit; live validation pending. Do not label v1.0.0 until verified.

## Enhanced evidence workflow
After deployment and SSM registration, run `bash scripts/preflight.sh`, then `bash scripts/snapshot.sh` and `bash scripts/test-connectivity.sh baseline`. Follow LABS.md, capture before/during/after evidence and fill evidence/results/EXPERIMENTS.md. Do not publish a validated release until the real AWS run passes. See ARTICLE.md for the draft.
