# Controlled experiments
Run from repository root with `source scripts/env.sh`. Use Bash. Capture each test with `set -o pipefail` and `tee` to evidence/raw (ignored by Git). Wait for route changes to converge. Restore and rerun baseline after EVERY fault. Never run on production.

## 01 Baseline
`bash scripts/test-connectivity.sh baseline`
Capture both TGW tables, associations, propagations and all six directional tests. Verify each endpoint responds locally first if needed.

## 02 Missing return route
```bash
aws ec2 delete-route --route-table-id "$ONPREM_RT" --destination-cidr-block 10.0.0.0/8
bash scripts/test-connectivity.sh return
aws ec2 create-route --route-table-id "$ONPREM_RT" --destination-cidr-block 10.0.0.0/8 --transit-gateway-id "$TGW"
bash scripts/test-connectivity.sh baseline
```
The default IGW route remains; the intended private return path is missing. Capture destination tcpdump if installed to prove arrival, not just timeout.

## 03 Blackhole
```bash
aws ec2 create-transit-gateway-route --transit-gateway-route-table-id "$SPOKES_RT" --destination-cidr-block 10.100.1.0/24 --blackhole
aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id "$SPOKES_RT" --filters Name=state,Values=active,blackhole
bash scripts/test-connectivity.sh blackhole
aws ec2 delete-transit-gateway-route --transit-gateway-route-table-id "$SPOKES_RT" --destination-cidr-block 10.100.1.0/24
bash scripts/test-connectivity.sh baseline
```

## 04 Segmentation failure
```bash
for a in "$PROD_ATTACHMENT" "$DEV_ATTACHMENT"; do aws ec2 enable-transit-gateway-route-table-propagation --transit-gateway-route-table-id "$SPOKES_RT" --transit-gateway-attachment-id "$a"; done
# Wait for both propagated routes.
bash scripts/test-connectivity.sh segmentation
for a in "$PROD_ATTACHMENT" "$DEV_ATTACHMENT"; do aws ec2 disable-transit-gateway-route-table-propagation --transit-gateway-route-table-id "$SPOKES_RT" --transit-gateway-attachment-id "$a"; done
bash scripts/test-connectivity.sh baseline
```

## 05 Security group and drift
```bash
aws ec2 revoke-security-group-ingress --group-id "$ONPREM_SG" --protocol tcp --port 8080 --cidr 10.0.0.0/8
bash scripts/test-connectivity.sh security
terraform -chdir=terraform plan -out=recovery.tfplan
# Inspect plan: expect recreation of HTTP rule, investigate any other changes.
terraform -chdir=terraform apply recovery.tfplan
bash scripts/test-connectivity.sh baseline
terraform -chdir=terraform plan
```
Capture plan and final matrix. A clean Terraform plan alone does not prove absence of unmanaged routes; inspect TGW tables too.

## Evidence protocol (mandatory before destruction)
Run `mkdir -p evidence/raw evidence/screenshots evidence/results` and `set -o pipefail`. Before baseline, run `bash scripts/preflight.sh | tee evidence/raw/preflight.txt`. For each scenario capture `bash scripts/snapshot.sh | tee evidence/raw/SCENARIO-routes.txt` before injection, after convergence, and after restoration. Record UTC times with `date -u +%FT%TZ` before injection and restoration and after the first fully passing baseline. Do not treat test execution errors as expected denials. Repeat baseline after each fault; stop on mismatch.

### Packet capture for return-path experiment
Open two SSM sessions using instance IDs from `terraform -chdir=terraform output -json instance_ids`. On onprem run `sudo timeout 30 tcpdump -ni any 'host 10.10.1.10 and (icmp or tcp port 8080)'`. On prod run `ping -c 2 -W 2 10.100.1.10; curl -v --connect-timeout 4 --max-time 6 http://10.100.1.10:8080`. Repeat before fault, during fault and after recovery. Save terminal output locally. Capture shows packets at the guest, not the precise downstream drop location. A timeout alone is insufficient. Verify local HTTP health independently.

### Final gate
Inspect actual associations, propagations and routes against the baseline (Terraform does not necessarily detect unmanaged additions). Save a final passing baseline, no-change plan, sanitized results, and cleanup evidence. Destroy, verify state empty and check tagged EC2, EBS, VPC, TGW and attachments. Review billing later for delayed charges. Never publish raw state, plan, credentials, account IDs or unreviewed logs.
