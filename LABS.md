# Hands-on AWS Transit Gateway Troubleshooting Guide

> Build it. Break it. Understand it. Share it.

**Author:** Bangaly Kaba

**Level:** Intermediate to Advanced

**Environment:** AWS Transit Gateway, Terraform, EC2 and Systems Manager

## 1. Introduction

A working network is only the beginning of understanding
cloud networking.

This guide teaches networking through controlled failures,
systematic investigation, and evidence-based recovery.

Rather than introducing configuration changes blindly,
you will predict their effects, observe the actual behavior,
and explain why the network responds as it does.

The exercises are based on experiments conducted on AWS
on December 28, 2026.

See the [Experimental Results](evidence/results/EXPERIMENTS.md)
for recorded observations and validation results.

## 2. Safety and Scope

WARNING: These experiments intentionally disrupt network
connectivity and introduce unauthorized reachability between
the simulated environments.

Run them only against the dedicated infrastructure created
by this repository.

Never run these commands against production infrastructure.

Before starting:

- Review the deployment instructions in README.md.
- Verify your AWS account, profile and region.
- Review current AWS pricing.
- Confirm that all three lab instances are SSM Online.
- Complete the application preflight.
- Keep a working management session available.
- Introduce only one failure at a time.
- Restore and validate the baseline after every experiment.
- Destroy the lab when finished.

This is a single-AZ educational architecture.

The On-Premises environment is simulated by an AWS VPC.
No actual hybrid VPN, Direct Connect or BGP is implemented.

## 3. Learning Path

| Lab | Topic | Primary skill |
|---|---|---|
| 00 | Preparation | Operational readiness |
| 01 | Baseline | Segmented routing |
| 02 | Missing return path | Asymmetric reachability |
| 03 | Blackhole route | Longest prefix matching |
| 04 | Segmentation violation | Route propagation |
| 05 | Security group failure | Application reachability and drift |
| 06 | Final validation | Evidence-based recovery |
| 07 | Cleanup | Resource lifecycle management |

## 4. Architecture Reference

| Environment | VPC CIDR | EC2 private IP |
|---|---|---|
| Production | 10.10.0.0/16 | 10.10.1.10 |
| Development | 10.20.0.0/16 | 10.20.1.10 |
| Simulated On-Premises | 10.100.0.0/16 | 10.100.1.10 |

### Transit Gateway Associations

| Attachment | Associated route table |
|---|---|
| Production | Spokes |
| Development | Spokes |
| On-Premises | Shared |

### Transit Gateway Propagations

| Route table | Propagated CIDRs |
|---|---|
| Spokes | 10.100.0.0/16 |
| Shared | 10.10.0.0/16, 10.20.0.0/16 |

### Important Concepts

Association determines which route table is consulted
for traffic arriving from an attachment.

Propagation determines which attachment routes are
automatically installed in a route table.

A VPC route table and a Transit Gateway route table
are separate routing decision points.

Successful communication requires an appropriate forward
path and an appropriate return path.

## LAB 00 — Preparation and Operational Readiness

### Learning Objective

Understand the difference between infrastructure
provisioning and operational readiness.

### Initialize the Environment

Run from the repository root after deploying the lab.

```bash
export AWS_PROFILE=networking-lab
export AWS_REGION=eu-west-1
export AWS_DEFAULT_REGION="$AWS_REGION"
export AWS_PAGER=""

set -o pipefail

mkdir -p evidence/raw
mkdir -p evidence/screenshots

source scripts/env.sh
```

The profile name is an example. Adapt it to your dedicated
AWS sandbox configuration.

Verify the selected identity:

```bash
aws sts get-caller-identity
```

Do not publish the account identity output.

Retrieve the instance IDs:

```bash
terraform -chdir=terraform output -json instance_ids
```

### Verify Systems Manager Registration

```bash
aws ssm describe-instance-information \
  --query 'InstanceInformationList[].[InstanceId,PingStatus]' \
  --output table
```

Confirm that the three instance IDs belonging to the lab
are present and Online.

Do not assume that a running EC2 instance is immediately
available through Systems Manager.

If an instance is missing, investigate:

- EC2 instance and system status checks.
- IAM instance profile.
- SSM agent status and logs.
- Outbound connectivity.
- DNS resolution.
- Instance bootstrap and cloud-init logs.

### Application Preflight

```bash
bash scripts/preflight.sh \
  2>&1 | tee evidence/raw/00-preflight.txt
```

The script verifies the availability of ping, curl and
tcpdump, the HTTP service status, a local HTTP response,
and listening sockets.

Inspect the returned output for all three instances.

If the preflight fails, stop and investigate before
starting the experiments.

### Recorded Observation

During the original experimental run, one instance
was not immediately available through Systems Manager.

The initial preflight failed with InvalidInstanceId.

All three instances subsequently became operational,
and the connectivity experiments proceeded successfully.

The exact cause of the initial registration delay was
not conclusively established.

### Knowledge Check

Does a successful Terraform apply guarantee that an
application is operational?

Answer: No. Resource provisioning and operational
readiness are different states.

## LAB 01 — Establish the Network Baseline

### Learning Objective

Understand how Transit Gateway associations and
propagations implement segmented connectivity.

### Hypothesis

Production and Development should be isolated from
each other.

Both should communicate bidirectionally with the
simulated On-Premises environment.

### Inspect Transit Gateway Associations

```bash
aws ec2 get-transit-gateway-route-table-associations \
  --transit-gateway-route-table-id "$SPOKES_RT"

aws ec2 get-transit-gateway-route-table-associations \
  --transit-gateway-route-table-id "$SHARED_RT"
```

Confirm that Production and Development are associated
with Spokes, while On-Premises is associated with Shared.

### Inspect Propagations

```bash
aws ec2 get-transit-gateway-route-table-propagations \
  --transit-gateway-route-table-id "$SPOKES_RT"

aws ec2 get-transit-gateway-route-table-propagations \
  --transit-gateway-route-table-id "$SHARED_RT"
```

### Inspect Installed Routes

```bash
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole

aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SHARED_RT" \
  --filters Name=state,Values=active,blackhole
```

### Capture the Initial State

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/01-initial-network-state.txt
```

### Run the Baseline Matrix

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/01-baseline.txt
```

### Expected Results

| Source | Destination | ICMP | HTTP |
|---|---|---|---|
| Production | Development | Deny | Deny |
| Production | On-Premises | Allow | Allow |
| Development | Production | Deny | Deny |
| Development | On-Premises | Allow | Allow |
| On-Premises | Production | Allow | Allow |
| On-Premises | Development | Allow | Allow |

Expected totals:

- 6 directional flows.
- 12 connectivity assertions.
- 8 allowed outcomes.
- 4 denied outcomes.
- Zero mismatches.

### Recorded Evidence

![Baseline connectivity](evidence/published/08-baseline-connectivity.png)

### Explain the Packet Path

Production-to-On-Premises traffic follows this logical
sequence:

1. Production EC2 sends traffic to 10.100.1.10.
2. The Production VPC route table selects the TGW route.
3. Traffic arrives through the Production attachment.
4. The Spokes route table is consulted.
5. The 10.100.0.0/16 route selects On-Premises.
6. The destination receives the traffic.
7. Return traffic enters the TGW through On-Premises.
8. The Shared route table selects Production.

Production-to-Development traffic fails because the
Spokes route table has no matching Development route.

### Knowledge Check

Why does the Production attachment not use the Shared
route table for its outgoing traffic?

Answer: Its association selects the Spokes route table.
Propagation into Shared does not change that association.

### Completion Gate

Do not proceed until the baseline matrix passes.

## LAB 02 — Missing Return Path

### Learning Objective

Demonstrate that successful forward delivery does not
guarantee successful end-to-end communication.

### Hypothesis

Removing the private return route from On-Premises
should prevent successful communication with Production
and Development.

Incoming requests may still reach the destination.

### Capture the Healthy State

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/02-before.txt
```

### Open Two Systems Manager Sessions

In separate local terminals, configure the same AWS
profile and region.

Production session:

```bash
aws ssm start-session \
  --target "$(terraform -chdir=terraform output \
    -json instance_ids | jq -er .prod)"
```

On-Premises session:

```bash
aws ssm start-session \
  --target "$(terraform -chdir=terraform output \
    -json instance_ids | jq -er .onprem)"
```

Run the following command inside the On-Premises session:

```bash
sudo timeout 60 tcpdump -nni any -p \
  'host 10.10.1.10 and (icmp or tcp port 8080)'
```

While the capture is running, execute inside Production:

```bash
ping -c 3 -W 2 10.100.1.10

curl -v --connect-timeout 4 --max-time 6 \
  http://10.100.1.10:8080
```

Observe the healthy ICMP request and reply sequence,
TCP handshake, and HTTP exchange.

![Healthy packet capture](evidence/published/09-tcpdump-baseline.png)

### Inject the Failure

Run in the local repository terminal, not inside EC2.

```bash
date -u +%FT%TZ \
  | tee evidence/raw/02-injection-time.txt

aws ec2 delete-route \
  --route-table-id "$ONPREM_RT" \
  --destination-cidr-block 10.0.0.0/8
```

Inspect the modified route table:

```bash
aws ec2 describe-route-tables \
  --route-table-ids "$ONPREM_RT" \
  | tee evidence/raw/02-missing-return-route.txt
```

Confirm that the private route is absent.

The local route and default Internet Gateway route
remain present.

### Observe the Failure

Repeat the Production ping and curl commands.

Expected behavior:

- ICMP replies are not received by Production.
- HTTP does not complete successfully.

### Investigate the Data Plane

Repeat the On-Premises packet capture while generating
traffic from Production.

Look for:

- Incoming ICMP echo requests.
- Outgoing ICMP echo replies.
- Incoming TCP SYN packets.
- Outgoing TCP SYN-ACK packets.
- An incomplete TCP handshake.

![Missing return path packet capture](evidence/published/12-tcpdump-return-path-failure.png)

The original experiment observed incoming requests
and outgoing replies at the destination.

The packet capture demonstrates guest-level packet
arrival and reply generation.

It does not establish the exact downstream location
where the return traffic was discarded.

### Optional Extended Validation

```bash
bash scripts/test-connectivity.sh return \
  2>&1 | tee evidence/raw/02-return-matrix.txt
```

The script expects all twelve connectivity assertions
to report denied outcomes in this mode.

This complete failure matrix was not recorded during
the original experimental run.

It is an additional reproduction exercise, not a
previously observed experimental result.

### Root Cause

The forward path remains available, but the intended
private return route is missing from the On-Premises
VPC route table.

A valid Transit Gateway route cannot compensate for
the missing VPC routing decision.

### Restore the Route

```bash
date -u +%FT%TZ \
  | tee evidence/raw/02-restoration-time.txt

aws ec2 create-route \
  --route-table-id "$ONPREM_RT" \
  --destination-cidr-block 10.0.0.0/8 \
  --transit-gateway-id "$TGW"
```

Verify that the route is present and active.

```bash
aws ec2 describe-route-tables \
  --route-table-ids "$ONPREM_RT"
```

### Validate Recovery

Repeat the packet capture and targeted connectivity
tests.

![Return path recovery](evidence/published/14-tcpdump-return-path-recovery.png)

Run the full baseline:

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/02-recovery.txt
```

After a successful result:

```bash
date -u +%FT%TZ \
  | tee evidence/raw/02-recovery-validated-time.txt
```

### Knowledge Check

Can a destination receive a TCP SYN and generate a
SYN-ACK while the client still experiences a timeout?

Answer: Yes. The reply may fail to reach the client
because the return path is unavailable.

### Completion Gate

The complete baseline must pass before continuing.

## LAB 03 — More-Specific Blackhole Route

### Learning Objective

Understand longest prefix matching and static
blackhole routes.

### Hypothesis

A static blackhole route for 10.100.1.0/24 should
override the broader propagated 10.100.0.0/16 route
for destinations within the more-specific prefix.

### Inspect the Healthy Routing State

```bash
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole
```

Confirm that 10.100.0.0/16 is present and active.

### Inject the Failure

```bash
date -u +%FT%TZ \
  | tee evidence/raw/03-injection-time.txt

aws ec2 create-transit-gateway-route \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --destination-cidr-block 10.100.1.0/24 \
  --blackhole
```

### Inspect Both Routes

```bash
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole \
  | tee evidence/raw/03-blackhole-route.txt
```

Wait until the expected blackhole route is visible.

| Prefix | Route behavior |
|---|---|
| 10.100.0.0/16 | Active propagated route |
| 10.100.1.0/24 | Static blackhole |

![More-specific blackhole](evidence/published/15-blackhole-route.png)

### Predict the Selected Route

Destination: 10.100.1.10

Both prefixes match the destination.

The /24 prefix is more specific than the /16 prefix.

Therefore, the blackhole route is selected.

### Observe the Failure

From the Production instance:

```bash
ping -c 3 -W 2 10.100.1.10

curl -v --connect-timeout 4 --max-time 6 \
  http://10.100.1.10:8080
```

Expected behavior: ICMP and HTTP fail.

### Investigate the Data Plane

On the On-Premises instance:

```bash
sudo timeout 60 tcpdump -nni any -p \
  'host 10.10.1.10 and (icmp or tcp port 8080)'
```

Generate traffic from Production while the capture
is running.

Compare this result with the missing return path
experiment.

In the original blackhole experiment, no packets
were displayed or captured by tcpdump.

However, its filter counter was nonzero. Therefore,
the capture alone is not conclusive proof that no
packet reached the guest.

The route inspection provides the primary evidence
for the expected forwarding behavior.

### Optional Extended Validation

```bash
bash scripts/test-connectivity.sh blackhole \
  2>&1 | tee evidence/raw/03-blackhole-matrix.txt
```

The script expects twelve denied outcomes.

The original failure-phase investigation used targeted
manual tests rather than a recorded complete matrix.

### Root Cause

The more-specific blackhole route overrides the
broader valid route for the tested destination.

The existence of an active broader route does not
guarantee reachability.

### Restore the Route Table

```bash
date -u +%FT%TZ \
  | tee evidence/raw/03-restoration-time.txt

aws ec2 delete-transit-gateway-route \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --destination-cidr-block 10.100.1.0/24
```

Verify that the blackhole is no longer present.

```bash
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole
```

Repeat the inspection if the previous state remains
temporarily visible.

Do not interpret API response time as route convergence
time.

### Validate Recovery

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/03-recovery.txt
```

After a successful result:

```bash
date -u +%FT%TZ \
  | tee evidence/raw/03-recovery-validated-time.txt
```

### Knowledge Check

Would the /24 blackhole necessarily affect a destination
outside 10.100.1.0/24 but inside 10.100.0.0/16?

Answer: No. The more-specific route only matches
destinations within its own prefix.

### Completion Gate

The blackhole must be absent and the baseline must pass.

## LAB 04 — Unintended Route Propagation

### Learning Objective

Understand how route propagation can unintentionally
remove an intended network segmentation boundary.

### Hypothesis

Propagating both spoke networks into the Spokes route
table should enable Production-to-Development and
Development-to-Production connectivity.

### Inspect the Healthy State

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/04-before.txt
```

The Spokes route table should contain only the
On-Premises propagated network.

### Inject the Failure

```bash
date -u +%FT%TZ \
  | tee evidence/raw/04-injection-time.txt

for attachment in "$PROD_ATTACHMENT" "$DEV_ATTACHMENT"
do
  aws ec2 enable-transit-gateway-route-table-propagation \
    --transit-gateway-route-table-id "$SPOKES_RT" \
    --transit-gateway-attachment-id "$attachment"
done
```

### Inspect the Changed Control Plane

```bash
aws ec2 get-transit-gateway-route-table-propagations \
  --transit-gateway-route-table-id "$SPOKES_RT"

aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole \
  | tee evidence/raw/04-unintended-routes.txt
```

Wait until both additional propagated routes are active.

Expected Spokes routes:

- 10.10.0.0/16
- 10.20.0.0/16
- 10.100.0.0/16

![Unintended propagated routes](evidence/published/18b-unintended-routes.png)

### Validate the Segmentation Violation

```bash
bash scripts/test-connectivity.sh segmentation \
  2>&1 | tee evidence/raw/04-segmentation-violation.txt
```

Expected results:

- 12 allowed outcomes.
- Zero denied outcomes.
- Zero mismatches.

![Segmentation violation](evidence/published/19-segmentation-violation.png)

Four previously denied assertions become allowed.

This is an experimental success but a security
segmentation failure.

### Root Cause

Production and Development remain associated with
the Spokes route table.

However, the newly propagated routes now provide
forwarding paths between the two environments.

Their existing security group rules permit the tested
private ICMP and TCP 8080 traffic.

No security group change was necessary to introduce
the unintended reachability.

### Restore Segmentation

```bash
date -u +%FT%TZ \
  | tee evidence/raw/04-restoration-time.txt

for attachment in "$PROD_ATTACHMENT" "$DEV_ATTACHMENT"
do
  aws ec2 disable-transit-gateway-route-table-propagation \
    --transit-gateway-route-table-id "$SPOKES_RT" \
    --transit-gateway-attachment-id "$attachment"
done
```

Inspect the route table again.

```bash
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id "$SPOKES_RT" \
  --filters Name=state,Values=active,blackhole
```

Confirm that only the On-Premises propagated route
remains.

### Validate Recovery

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/04-recovery.txt
```

After a successful result:

```bash
date -u +%FT%TZ \
  | tee evidence/raw/04-recovery-validated-time.txt
```

### Knowledge Check

Why is successful connectivity not always a desirable
result?

Answer: Connectivity must be evaluated against the
intended security policy. An unauthorized connection
can represent a segmentation failure.

### Completion Gate

Both inter-spoke directions must return to their
expected denied state.

## LAB 05 — Security Group Failure and Terraform Drift

### Learning Objective

Differentiate IP reachability from application access,
and recover a manually removed Terraform-managed rule.

### Hypothesis

Removing TCP 8080 ingress from the On-Premises security
group should block new HTTP connections toward that
environment while preserving ICMP connectivity.

### Inspect the Security Group

```bash
aws ec2 describe-security-groups \
  --group-ids "$ONPREM_SG" \
  | tee evidence/raw/05-security-group-before.txt
```

Confirm that the TCP 8080 ingress rule exists.

### Inject the Failure

```bash
date -u +%FT%TZ \
  | tee evidence/raw/05-injection-time.txt

aws ec2 revoke-security-group-ingress \
  --group-id "$ONPREM_SG" \
  --protocol tcp \
  --port 8080 \
  --cidr 10.0.0.0/8
```

### Observe the Symptoms

From Production:

```bash
ping -c 3 -W 2 10.100.1.10

curl -v --connect-timeout 4 --max-time 6 \
  http://10.100.1.10:8080
```

Expected behavior:

- Ping succeeds.
- HTTP fails.

![ICMP versus HTTP failure](evidence/published/22-icmp-vs-http-failure.png)

### Verify Application Health Independently

Inside the On-Premises instance:

```bash
systemctl status network-lab.service --no-pager

ss -lntp

curl -i --connect-timeout 4 --max-time 6 \
  http://127.0.0.1:8080
```

Expected findings:

- The HTTP service is active.
- TCP port 8080 is listening.
- The local HTTP request succeeds.
- The response contains Hello from onprem.

![Local application health](evidence/published/23-local-application-health.png)

### Run the Complete Failure Matrix

From the local repository terminal:

```bash
bash scripts/test-connectivity.sh security \
  2>&1 | tee evidence/raw/05-security-validation.txt
```

| Source | Destination | ICMP | HTTP |
|---|---|---|---|
| Production | Development | Deny | Deny |
| Production | On-Premises | Allow | Deny |
| Development | Production | Deny | Deny |
| Development | On-Premises | Allow | Deny |
| On-Premises | Production | Allow | Allow |
| On-Premises | Development | Allow | Allow |

Expected totals:

- 6 allowed outcomes.
- 6 denied outcomes.
- Zero mismatches.

Security groups are stateful.

Responses to permitted connections initiated from
On-Premises can return without a matching inbound
rule for the response traffic.

### Root Cause

The network routing configuration remains available,
and the destination application is operational.

The missing TCP 8080 ingress rule prevents the
tested incoming HTTP connections.

### Detect Terraform Drift

```bash
terraform -chdir=terraform plan \
  -out=recovery.tfplan -no-color \
  2>&1 | tee evidence/raw/05-drift-plan.txt
```

Inspect the complete plan.

The original experiment reported:

Plan: 1 to add, 0 to change, 0 to destroy.

The missing resource was the On-Premises HTTP ingress
rule managed by Terraform.

![Terraform drift detection](evidence/published/24-terraform-drift-detection.png)

Do not apply a recovery plan containing unexpected
resource modifications.

### Recover the Managed Configuration

```bash
date -u +%FT%TZ \
  | tee evidence/raw/05-restoration-time.txt

terraform -chdir=terraform apply \
  -no-color recovery.tfplan \
  2>&1 | tee evidence/raw/05-terraform-recovery.txt
```

Verify that the TCP 8080 rule has been restored.

```bash
aws ec2 describe-security-groups \
  --group-ids "$ONPREM_SG"
```

### Validate Recovery

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/05-recovery.txt
```

After a successful result:

```bash
date -u +%FT%TZ \
  | tee evidence/raw/05-recovery-validated-time.txt
```

### Knowledge Check

Does successful ping prove that an HTTP application
is accessible?

Answer: No. ICMP and TCP are different protocols and
may be subject to different security rules.

### Completion Gate

The TCP 8080 rule must be restored and the complete
baseline must pass.

## LAB 06 — Final Recovery Validation

### Learning Objective

Demonstrate that successful recovery requires both
configuration inspection and behavioral validation.

### Run the Final Connectivity Matrix

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/06-final-baseline.txt
```

![Final baseline](evidence/published/26-final-baseline.png)

### Capture the Final Routing State

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/06-final-network-state.txt
```

### Compare Initial and Final Snapshots

```bash
diff -u \
  <(tail -n +2 evidence/raw/01-initial-network-state.txt) \
  <(tail -n +2 evidence/raw/06-final-network-state.txt)
```

The first line contains the snapshot timestamp and
is excluded from the comparison.

The original experimental snapshots matched after
excluding their timestamps.

Future runs may produce different JSON ordering.
Investigate differences rather than assuming every
textual difference represents a routing change.

The snapshots cover selected routing resources.
They are not complete AWS account state captures.

### Check Terraform Drift

```bash
terraform -chdir=terraform plan -no-color \
  2>&1 | tee evidence/raw/06-final-terraform-plan.txt
```

Expected result:

No changes. Your infrastructure matches the configuration.

A clean Terraform plan does not necessarily detect
unmanaged routes or propagations added outside Terraform.

Inspect the actual AWS routing configuration independently.

### Final Validation Criteria

- All twelve baseline assertions match.
- No unintended blackhole route remains.
- No unintended spoke propagation remains.
- The On-Premises private return route is restored.
- The TCP 8080 security group rule is restored.
- Terraform reports no unexpected changes.
- The captured routing state matches the intended baseline.

## LAB 07 — Responsible Infrastructure Cleanup

### Learning Objective

Understand that temporary cloud infrastructure must
be explicitly removed and independently verified.

### Preserve Evidence

Before destroying the infrastructure, save the required
logs, screenshots and experiment notes.

Keep raw evidence private.

Do not publish Terraform state, saved plans, credentials,
account identifiers or unreviewed logs.

### Record Resource Identifiers

Before destruction, save the Terraform outputs locally:

```bash
terraform -chdir=terraform output -json \
  > evidence/raw/07-resource-identifiers.json
```

These identifiers can support post-destruction checks.

### Review the Destruction Plan

```bash
terraform -chdir=terraform plan \
  -destroy -out=destroy.tfplan -no-color \
  2>&1 | tee evidence/raw/07-destroy-plan.txt
```

Inspect the plan carefully.

The original experiment planned the destruction of
51 Terraform-managed resources.

### Destroy the Lab

```bash
date -u +%FT%TZ \
  | tee evidence/raw/07-destroy-start.txt

terraform -chdir=terraform apply \
  -no-color destroy.tfplan \
  2>&1 | tee evidence/raw/07-destroy.txt
```

### Verify Terraform State

```bash
terraform -chdir=terraform state list
```

The state list should be empty.

### Independently Verify AWS Resources

The following checks use the project tag configured
in Terraform.

```bash
aws ec2 describe-instances \
  --filters \
    Name=tag:Project,Values=tgw-resilience-lab \
    Name=instance-state-name,Values=pending,running,shutting-down,stopping,stopped \
  --query 'Reservations[].Instances[].InstanceId'

aws ec2 describe-volumes \
  --filters Name=tag:Project,Values=tgw-resilience-lab \
  --query 'Volumes[].VolumeId'

aws ec2 describe-vpcs \
  --filters Name=tag:Project,Values=tgw-resilience-lab \
  --query 'Vpcs[].VpcId'
```

Retrieve the saved Transit Gateway identifier:

```bash
LAB_TGW=$(jq -er '.transit_gateway_id.value' \
  evidence/raw/07-resource-identifiers.json)
```

Inspect the gateway and its attachments:

```bash
aws ec2 describe-transit-gateways \
  --transit-gateway-ids "$LAB_TGW"

aws ec2 describe-transit-gateway-attachments \
  --filters Name=transit-gateway-id,Values="$LAB_TGW" \
  --query "TransitGatewayAttachments[?State!='deleted']"
```

A deleted gateway may remain visible temporarily
or eventually return a resource-not-found error.

Investigate authorization and unexpected API errors
rather than interpreting them as successful cleanup.

Check the saved resource identifiers where necessary,
especially if multiple labs use the same project tag.

Never delete unrelated resources.

![AWS cleanup verification](evidence/published/29b-aws-cleanup-verification.png)

The original experiment successfully destroyed all
51 managed resources.

Its independent AWS cleanup checks returned no
remaining resources in the queried categories.

These checks are not an exhaustive account-wide audit.

Review AWS billing later because usage reporting
may be delayed.

## 5. Experimental Evidence Protocol

For every failure scenario, record:

| Field | Description |
|---|---|
| Scenario | Failure being investigated |
| Hypothesis | Predicted network behavior |
| Initial state | Healthy configuration |
| Injection time | UTC timestamp before the change |
| Observations | Actual connectivity results |
| Control plane | Routes, associations or security rules |
| Data plane | Packet captures where relevant |
| Root cause | Evidence-supported explanation |
| Restoration time | UTC timestamp before recovery |
| Validation time | Timestamp after successful baseline |
| Limitations | Unverified assumptions and test scope |

### Evidence Integrity

The original experiment includes twelve selected
screenshots and a SHA-256 manifest.

```bash
(
  cd evidence/published || exit 1
  sha256sum -c ../SHA256SUMS
)
```

Do not overwrite the original published experimental
evidence when reproducing the lab.

Store your own observations in the ignored raw
evidence directory.

Checksums verify integrity relative to the manifest,
not independent experimental authenticity.

### Timing Interpretation

The recorded investigation and recovery durations
include manual activities, evidence collection,
waiting and sequential validation.

They are not measurements of AWS route convergence
or production recovery service-level objectives.

## 6. Reusable Troubleshooting Framework

When a network connection fails, investigate in
this order:

1. Define the expected communication.
2. Inspect the source VPC route table.
3. Inspect the TGW association and selected route.
4. Validate the return path.
5. Inspect security groups, network ACLs and host filtering.
6. Verify application health and listening ports.
7. Restore the intended state and retest.

A timeout is a symptom, not a root cause.

Combine configuration inspection, packet-level
observations and application-level validation.

## 7. Final Knowledge Assessment

Before completing the lab, answer these questions.

1. What is the difference between association and propagation?
2. Why can a packet reach a destination without its reply
   reaching the source?
3. Why does a /24 blackhole override a matching /16 route?
4. How can route propagation introduce unintended connectivity?
5. Why can ping succeed while HTTP fails?
6. Why is a clean Terraform plan insufficient to prove
   that no unmanaged routes exist?
7. Why should denied connectivity be included in automated tests?
8. Why does Terraform completion not guarantee SSM readiness?
9. Why is stopping EC2 insufficient to eliminate all lab costs?
10. Why are recovery validation durations not equivalent to
    route convergence measurements?

### Answer Key

1. Association selects the ingress TGW route table;
   propagation installs attachment routes.
2. Forward and return paths involve separate routing decisions.
3. Longest prefix matching selects the more-specific route.
4. Additional routes can create forwarding paths between
   previously isolated networks.
5. ICMP and TCP can be governed by different security rules.
6. Terraform may not manage resources added outside its configuration.
7. Security policies require validation of both permitted
   and prohibited communication.
8. Agent registration, bootstrap and application initialization
   can continue after resource provisioning.
9. TGW attachments, storage and other resources may continue
   generating charges.
10. The recorded durations include human actions and
    sequential testing overhead.

## 8. Experimental Results and Further Reading

- [Project Overview](README.md)
- [Experimental Results](evidence/results/EXPERIMENTS.md)
- [Experimental Environment](evidence/results/ENVIRONMENT.md)
- [Visual Evidence Catalog](evidence/README.md)
- [AWS Transit Gateway Documentation](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html)

---

**Build it. Break it. Understand it. Share it.**
