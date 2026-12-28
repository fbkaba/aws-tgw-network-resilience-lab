# AWS Transit Gateway Network Resilience Lab

> Build it. Break it. Understand it. Share it.

![AWS](https://img.shields.io/badge/AWS-Transit_Gateway-FF9900)
![Terraform](https://img.shields.io/badge/Terraform-Infrastructure_as_Code-844FBA)
![Region](https://img.shields.io/badge/Region-eu--west--1-blue)
![Validation](https://img.shields.io/badge/Assertions-96%2F96-success)
![Purpose](https://img.shields.io/badge/Purpose-Educational-informational)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A hands-on AWS networking lab exploring network segmentation,
controlled failure injection, packet-level troubleshooting,
automated connectivity validation, and infrastructure recovery
using Terraform.

The objective is not simply to build a working network.

It is to understand why it works, why it fails, how to isolate
the cause of a failure, and how to verify that recovery has
actually restored the intended behavior.

Developed by **Bangaly Kaba — Architect & Technical Leader**.

---

## Table of Contents

- [Why This Lab?](#why-this-lab)
- [Experimental Highlights](#experimental-highlights)
- [Architecture](#architecture)
- [Learning Objectives](#learning-objectives)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Controlled Failure Experiments](#controlled-failure-experiments)
- [Experimental Results](#experimental-results)
- [Troubleshooting Framework](#troubleshooting-framework)
- [Evidence and Reproducibility](#evidence-and-reproducibility)
- [Security Considerations](#security-considerations)
- [Cost Considerations](#cost-considerations)
- [Cleanup](#cleanup)
- [Repository Structure](#repository-structure)
- [Limitations](#limitations)
- [Future Work](#future-work)
- [References](#references)
- [Contributing](#contributing)
- [License](#license)
- [About the Author](#about-the-author)

## Why This Lab?

Cloud networking is often learned by building architectures
that work.

However, some of the most valuable lessons emerge when those
architectures stop working.

This project takes a different approach:

1. Build a segmented AWS network.
2. Establish and validate its expected behavior.
3. Introduce one controlled failure at a time.
4. Observe the resulting symptoms.
5. Investigate the control plane and data plane.
6. Restore the intended configuration.
7. Validate recovery before moving forward.

The lab is designed for cloud engineers, network engineers,
solutions architects, and learners preparing for advanced
AWS networking topics.

It emphasizes reasoning and evidence rather than memorizing
configuration steps.

## Experimental Highlights

The infrastructure was deployed and experimentally validated
on AWS on December 28, 2026.

| Metric | Observed result |
|---|---:|
| AWS Region | eu-west-1 |
| Terraform-managed resources initially created | 51 |
| VPCs | 3 |
| Transit Gateway attachments | 3 |
| Transit Gateway route tables | 2 |
| Controlled failure scenarios | 4 |
| Complete connectivity matrix runs | 8 |
| Directional flow tests | 48 |
| Automated connectivity assertions | 96 |
| Assertions matching expected outcomes | 96/96 |
| Failure scenarios recovered | 4/4 |
| Original managed resources destroyed | 51/51 |

The 96 assertions include both expected successful connections
and expected connectivity denials.

They do not represent 96 successful connections, an availability
measurement, or a production service-level objective.

## Architecture

The lab consists of three VPCs connected through a centralized
AWS Transit Gateway.

Two independent Transit Gateway route tables enforce the
intended network segmentation.

```mermaid
flowchart TB
    P["Production VPC<br/>10.10.0.0/16<br/>EC2: 10.10.1.10"]
    D["Development VPC<br/>10.20.0.0/16<br/>EC2: 10.20.1.10"]
    O["Simulated On-Premises VPC<br/>10.100.0.0/16<br/>EC2: 10.100.1.10"]

    subgraph TGW["AWS Transit Gateway"]
        S["Spokes Route Table<br/>10.100.0.0/16"]
        H["Shared Route Table<br/>10.10.0.0/16<br/>10.20.0.0/16"]
    end

    P -->|Association| S
    D -->|Association| S
    O -->|Association| H

    O -.->|Propagation| S
    P -.->|Propagation| H
    D -.->|Propagation| H
```

The diagram represents logical route table relationships,
not packet forwarding directions.

### Network Addressing

| Environment | VPC CIDR | Subnet | EC2 private IP |
|---|---|---|---|
| Production | 10.10.0.0/16 | 10.10.1.0/24 | 10.10.1.10 |
| Development | 10.20.0.0/16 | 10.20.1.0/24 | 10.20.1.10 |
| Simulated On-Premises | 10.100.0.0/16 | 10.100.1.0/24 | 10.100.1.10 |

Each VPC contains:

- One subnet.
- One EC2 t3.micro instance running Amazon Linux 2023.
- One Internet Gateway.
- One custom VPC route table.
- One security group.
- One Transit Gateway VPC attachment.
- One HTTP test endpoint listening on TCP port 8080.

### Transit Gateway Routing Design

Default Transit Gateway route table association and propagation
are disabled.

All associations and propagations are explicitly configured
using Terraform.

| TGW route table | Associated attachments | Propagated networks |
|---|---|---|
| Spokes | Production, Development | 10.100.0.0/16 |
| Shared | Simulated On-Premises | 10.10.0.0/16, 10.20.0.0/16 |

An association determines which Transit Gateway route table
is consulted for traffic arriving from an attachment.

A propagation determines which attachment routes are
automatically installed in a route table.

These are separate mechanisms.

### VPC Routing Design

Each VPC route table contains the following routing logic:

| Destination | Target |
|---|---|
| VPC CIDR | Local |
| 10.0.0.0/8 | Transit Gateway |
| 0.0.0.0/0 | Internet Gateway |

The local VPC route is more specific than the aggregated
10.0.0.0/8 route.

The Internet Gateway supports outbound management connectivity
and package installation through public IPv4 addresses.

### Expected Baseline Connectivity

| Source | Destination | ICMP | HTTP 8080 |
|---|---|---|---|
| Production | Development | Denied | Denied |
| Production | On-Premises | Allowed | Allowed |
| Development | Production | Denied | Denied |
| Development | On-Premises | Allowed | Allowed |
| On-Premises | Production | Allowed | Allowed |
| On-Premises | Development | Allowed | Allowed |

Production and Development are isolated from each other
for the tested traffic, while both can communicate with
the simulated On-Premises environment.

The segmentation is primarily enforced by Transit Gateway
routing rather than restrictive inter-environment security
group rules.

> The On-Premises environment is another AWS VPC.
> This lab does not implement a real hybrid connection,
> Site-to-Site VPN, Direct Connect, or BGP.

## Learning Objectives

After completing this lab, readers should be able to:

- Explain Transit Gateway attachments.
- Differentiate route table association from propagation.
- Implement segmented hub-and-spoke routing.
- Analyze forward and return traffic paths.
- Understand longest prefix matching.
- Explain the behavior of static blackhole routes.
- Identify unintended reachability caused by route propagation.
- Differentiate network reachability from application access.
- Investigate connectivity using packet captures.
- Validate expected allowed and denied connections.
- Detect and recover selected infrastructure drift with Terraform.
- Verify recovery through repeatable connectivity tests.
- Remove temporary AWS infrastructure responsibly.

## Prerequisites

### Local Environment

- Terraform 1.6 or later.
- AWS CLI v2.
- Bash.
- jq.
- Git.
- AWS Session Manager plugin for interactive sessions.

Linux or WSL 2 is recommended for the supplied Bash scripts.

### AWS Environment

Use a dedicated AWS sandbox or an isolated learning environment.

The executing identity requires permissions for the relevant
EC2, Transit Gateway, IAM, and Systems Manager operations,
including the creation and deletion of lab resources.

Use temporary credentials or an appropriately scoped role
where possible.

Do not run the experiments against production infrastructure.

### Tested Environment

| Component | Recorded version |
|---|---|
| Ubuntu | 24.04.5 LTS |
| Execution environment | WSL 2 |
| Terraform | 1.17.3 |
| Terraform AWS Provider | 6.75.0 |
| AWS CLI | 2.44.8 |
| Session Manager Plugin | 1.2.936.0 |
| Bash | 5.2.21 |
| jq | 1.7 |

These versions were recorded after the experimental run.

See [Experimental Environment](evidence/results/ENVIRONMENT.md)
for full version and Git traceability information.

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/fbkaba/aws-tgw-network-resilience-lab.git

cd aws-tgw-network-resilience-lab
```

### 2. Configure AWS Access

Configure a dedicated AWS CLI profile using your preferred
authentication method.

The following example assumes an existing profile named
networking-lab.

```bash
export AWS_PROFILE=networking-lab
export AWS_REGION=eu-west-1
export AWS_DEFAULT_REGION="$AWS_REGION"
export AWS_PAGER=""

aws sts get-caller-identity
```

Confirm that the returned identity belongs to your intended
sandbox account before continuing.

Do not publish the identity output.

### 3. Prepare the Evidence Workspace

```bash
mkdir -p evidence/raw
mkdir -p evidence/screenshots
mkdir -p evidence/results

set -o pipefail
```

Raw logs and original screenshots are intended for local use.

### 4. Initialize and Validate Terraform

```bash
terraform -chdir=terraform init

terraform -chdir=terraform fmt -check -recursive

terraform -chdir=terraform validate
```

### 5. Review the Deployment Plan

```bash
terraform -chdir=terraform plan \
  -out=lab.tfplan -no-color \
  2>&1 | tee evidence/raw/terraform-plan.txt
```

Inspect the complete plan.

The original experimental deployment planned 51 managed
resources.

Stop and investigate any unexpected changes before applying.

Review AWS pricing and configure an appropriate budget
notification before deployment.

### 6. Deploy the Lab

This step creates billable AWS resources.

```bash
terraform -chdir=terraform apply \
  -no-color lab.tfplan \
  2>&1 | tee evidence/raw/terraform-apply.txt
```

Inspect the deployment result and initialize the environment.

```bash
source scripts/env.sh

terraform -chdir=terraform output
```

### 7. Verify Operational Readiness

Terraform completion does not guarantee that all instances
are ready to receive Systems Manager commands.

```bash
aws ssm describe-instance-information \
  --query 'InstanceInformationList[].[InstanceId,PingStatus]' \
  --output table
```

Compare the instance IDs with:

```bash
terraform -chdir=terraform output -json instance_ids
```

Wait until all three lab instances report Online.

If an instance does not become available, investigate its
IAM instance profile, SSM agent, network connectivity,
instance status, and bootstrap logs.

Then run the application preflight:

```bash
bash scripts/preflight.sh \
  2>&1 | tee evidence/raw/preflight.txt
```

The preflight checks required diagnostic tools, the HTTP
service, local application response, and listening sockets.

Do not proceed until these checks succeed.

### 8. Capture the Initial Network State

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/initial-network-state.txt
```

### 9. Validate Baseline Connectivity

```bash
bash scripts/test-connectivity.sh baseline \
  2>&1 | tee evidence/raw/baseline.txt
```

The expected result is:

- Six directional flow tests.
- Twelve connectivity assertions.
- Eight allowed connections.
- Four expected denials.
- No mismatches.

![Baseline connectivity](evidence/published/08-baseline-connectivity.png)

Investigate any mismatch before introducing a failure.

## Controlled Failure Experiments

The lab introduces four independent failure scenarios.

Restore and validate the baseline after each experiment.

### Experiment 01 — Missing Return Path

**Question:** Can a request reach its destination while the
application remains unreachable?

Remove the private return route from the simulated
On-Premises VPC.

Observe failed connectivity and use tcpdump to investigate
whether incoming requests and outgoing replies are visible
at the destination.

**Key lesson:** Successful forward delivery does not guarantee
successful end-to-end communication.

### Experiment 02 — More-Specific Blackhole Route

**Question:** What happens when a more-specific route conflicts
with a broader valid route?

Introduce a static blackhole route for 10.100.1.0/24 into
the Spokes Transit Gateway route table.

The broader propagated 10.100.0.0/16 route remains present.

**Key lesson:** Longest prefix matching can override an
otherwise valid forwarding path.

![Blackhole route](evidence/published/15-blackhole-route.png)

### Experiment 03 — Unintended Route Propagation

**Question:** Can a routing configuration change silently
remove an intended security boundary?

Propagate Production and Development routes into the
Spokes route table.

Validate the newly available inter-spoke connectivity.

**Key lesson:** Route propagation is a reachability decision
with potential security consequences.

### Experiment 04 — Security Group Failure and Terraform Drift

**Question:** Why can ping succeed while an application fails?

Remove the TCP 8080 ingress rule from the simulated
On-Premises security group.

Compare ICMP and HTTP results, verify the local application,
and inspect the Terraform recovery plan.

**Key lesson:** Network reachability and application
accessibility are different properties.

![Terraform drift detection](evidence/published/24-terraform-drift-detection.png)

### Run the Experiments

Follow the complete step-by-step instructions in:

**[Hands-on Lab Guide — LABS.md](LABS.md)**

Never introduce multiple faults simultaneously during the
initial learning exercises.

## Experimental Results

### Observed Failure Behavior

| Scenario | Observed symptom | Diagnostic finding |
|---|---|---|
| Missing return path | Production-to-On-Premises ICMP and HTTP failed | Incoming requests and outgoing replies observed at the destination |
| Blackhole route | Production-to-On-Premises ICMP and HTTP failed | More-specific blackhole route selected for the tested destination |
| Unintended propagation | Production and Development became mutually reachable | Both spoke networks appeared in the Spokes route table |
| Security group failure | ICMP succeeded while HTTP failed toward On-Premises | TCP 8080 ingress rule missing; local application remained healthy |

### Automated Validation Results

| Validation stage | Allowed | Denied | Matched |
|---|---:|---:|---:|
| Initial baseline | 8 | 4 | 12/12 |
| Return-path recovery | 8 | 4 | 12/12 |
| Blackhole recovery | 8 | 4 | 12/12 |
| Segmentation violation | 12 | 0 | 12/12 |
| Segmentation recovery | 8 | 4 | 12/12 |
| Security group failure | 6 | 6 | 12/12 |
| Security group recovery | 8 | 4 | 12/12 |
| Final baseline | 8 | 4 | 12/12 |
| **Total** | **66** | **30** | **96/96** |

The failure phases of the missing return path and blackhole
experiments were investigated using targeted manual tests.

Their complete automated failure matrices were not recorded
and are therefore excluded from the 96 assertions.

### Final Recovery Validation

The final experimental state was validated through:

- A complete passing baseline connectivity matrix.
- A Terraform plan reporting no changes.
- A comparison of the captured initial and final routing states.
- Verification of restored Transit Gateway associations,
  propagations, and routes.

![Final baseline](evidence/published/26-final-baseline.png)

A clean Terraform plan alone is not sufficient to prove
the absence of unmanaged routing changes.

Read the full [Experimental Results](evidence/results/EXPERIMENTS.md)
for detailed observations, timelines, evidence, and limitations.

## Troubleshooting Framework

The experiments follow a reusable seven-step methodology.

| Step | Investigation |
|---|---|
| 1 | Define the expected source, destination, protocol, and behavior |
| 2 | Inspect the source VPC route table |
| 3 | Identify the TGW association and selected destination route |
| 4 | Validate the complete return path |
| 5 | Inspect security groups, network ACLs, and host filtering |
| 6 | Verify application health and listening ports |
| 7 | Restore the intended state and repeat the connectivity tests |

Avoid treating a timeout as a root cause.

A timeout is a symptom that requires investigation.

Whenever possible, combine control-plane inspection,
data-plane observations, and application-level validation.

## Evidence and Reproducibility

The experimental documentation includes:

- Four controlled failure scenarios.
- Eight complete automated connectivity matrix runs.
- Twelve selected visual evidence files.
- UTC experiment timestamps.
- Packet-level observations.
- Infrastructure drift and recovery evidence.
- Final cleanup verification.
- SHA-256 checksums for published screenshots.

### Documentation

| Resource | Purpose |
|---|---|
| [Evidence Catalog](evidence/README.md) | Visual evidence index |
| [Experimental Results](evidence/results/EXPERIMENTS.md) | Detailed findings |
| [Experimental Environment](evidence/results/ENVIRONMENT.md) | Versions and Git traceability |
| [SHA-256 Manifest](evidence/SHA256SUMS) | Screenshot integrity checks |
| [Hands-on Lab Guide](LABS.md) | Reproduction instructions |

Verify the published screenshot checksums:

```bash
(
  cd evidence/published || exit 1
  sha256sum -c ../SHA256SUMS
)
```

Checksums verify file integrity relative to the manifest.
They are not independent proof of experimental authenticity.

The original infrastructure configuration is associated
with Git tag v0.1.0.

That tag identifies the initial validated and planned
configuration, not a fully documented experimental release.

## Security Considerations

The lab includes several security-conscious design choices:

- No public inbound SSH rules.
- No public inbound HTTP rules.
- Systems Manager-based administration.
- IMDSv2 required.
- Encrypted EC2 root volumes.
- Explicit Transit Gateway routing configuration.

The following compromises are intentional for this temporary
educational environment:

- Public IPv4 addresses for outbound management connectivity.
- Broad private ICMP and TCP 8080 ingress rules.
- Unrestricted outbound security group traffic.
- A simple HTTP test service without TLS or authentication.
- Single Availability Zone deployment.

These choices are not recommendations for production
workloads.

Never publish credentials, Terraform state, saved plans,
unreviewed logs, or sensitive account information.

## Cost Considerations

This lab creates billable AWS resources.

Potential charges include:

- Transit Gateway attachments.
- Transit Gateway data processing.
- EC2 instances.
- EBS volumes.
- Public IPv4 addresses.
- Applicable data transfer.

The architecture avoids NAT Gateways and dedicated VPC
interface endpoints to reduce lab complexity and cost.

Actual costs depend on the AWS Region, resource lifetime,
traffic, pricing, credits, and taxes.

Check current AWS pricing before deploying.

AWS Budget notifications are useful safeguards but are
not hard spending limits.

Stopping EC2 instances does not eliminate Transit Gateway
attachment charges.

Destroy the infrastructure when the experiments are complete.

## Cleanup

### 1. Restore the Intended Configuration

Remove manually introduced routes and propagations and
restore the security group configuration.

Run the final baseline:

```bash
bash scripts/test-connectivity.sh baseline
```

Inspect the final routing state:

```bash
bash scripts/snapshot.sh \
  2>&1 | tee evidence/raw/final-network-state.txt
```

Check for Terraform-managed drift:

```bash
terraform -chdir=terraform plan
```

Investigate unexpected changes before continuing.

### 2. Review the Destruction Plan

```bash
terraform -chdir=terraform plan \
  -destroy -out=destroy.tfplan
```

Confirm that the plan targets only the intended lab resources.

### 3. Destroy the Infrastructure

```bash
terraform -chdir=terraform apply \
  -no-color destroy.tfplan \
  2>&1 | tee evidence/raw/terraform-destroy.txt
```

### 4. Verify Cleanup

```bash
terraform -chdir=terraform state list
```

The state list should be empty after successful destruction.

Independently verify that the lab instances, EBS volumes,
VPCs, Transit Gateway, and attachments have been removed
or reached their expected terminal states.

The original experimental run successfully destroyed all
51 managed resources.

![AWS cleanup verification](evidence/published/29b-aws-cleanup-verification.png)

The recorded AWS cleanup checks returned no remaining
resources in the categories queried.

This does not constitute an exhaustive account-wide audit.

Review AWS billing later because usage reporting may be delayed.

## Repository Structure

```text
aws-tgw-network-resilience-lab/
├── README.md
├── LABS.md
├── ARTICLE.md
├── LICENSE
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── terraform/
│   ├── main.tf
│   ├── outputs.tf
│   └── .terraform.lock.hcl
├── scripts/
│   ├── env.sh
│   ├── preflight.sh
│   ├── snapshot.sh
│   └── test-connectivity.sh
└── evidence/
    ├── README.md
    ├── SHA256SUMS
    ├── published/
    └── results/
        ├── ENVIRONMENT.md
        └── EXPERIMENTS.md
```

Raw evidence, original screenshots, Terraform state,
saved plans, and private review files are excluded from
the intended public repository.

## Limitations

This project is an educational sandbox, not a production
reference architecture.

Important limitations include:

- Single Availability Zone.
- Simulated rather than actual On-Premises connectivity.
- No VPN, Direct Connect, or BGP implementation.
- No high-availability or performance benchmarking.
- No production-grade application security.
- Dynamic Amazon Linux AMI selection.
- Sequential connectivity testing.
- Manual verification of SSM readiness before testing.
- Limited classification of some connectivity errors.
- Network snapshots are not exhaustive AWS state captures.

The recorded investigation and recovery durations include
manual actions, evidence collection, and test execution.

They must not be interpreted as AWS route convergence
benchmarks or production recovery objectives.

## Future Work

Potential extensions include:

- AWS Site-to-Site VPN.
- BGP route advertisement and troubleshooting.
- Multi-AZ network resilience.
- Centralized network inspection.
- VPC Flow Logs analysis.
- Automated SSM readiness checks.
- Improved connectivity error classification.
- Normalized network state comparisons.
- Additional automated failure scenarios.

## References

- [AWS Transit Gateway Documentation](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html)
- [Transit Gateway Route Tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html)
- [VPC Route Tables](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [AWS Systems Manager Documentation](https://docs.aws.amazon.com/systems-manager/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS Transit Gateway Pricing](https://aws.amazon.com/transit-gateway/pricing/)
- [AWS EC2 Pricing](https://aws.amazon.com/ec2/pricing/)

## Contributing

Technical feedback, corrections, troubleshooting insights,
and suggestions for additional educational experiments
are welcome through GitHub Issues.

Please avoid including sensitive AWS information in
public issue reports.

For contribution guidelines, see [CONTRIBUTING.md](CONTRIBUTING.md).

For security considerations, see [SECURITY.md](SECURITY.md).

For project history, see [CHANGELOG.md](CHANGELOG.md).

## License

This project is distributed under the MIT License.

Copyright (c) 2026 Bangaly Kaba.

See [LICENSE](LICENSE) for the full license text.

Third-party trademarks and materials remain subject
to their respective rights and applicable terms.

## About the Author

**Bangaly Kaba**

Architect & Technical Leader working in financial services,
with an interest in cloud architecture, advanced networking,
infrastructure automation, and knowledge sharing.

This project is part of an ongoing effort to transform
hands-on technical experience into practical learning
resources for the AWS community.

---

**Build it. Break it. Understand it. Share it.**

## Visual Learning Guide

Seven project-created illustrations explain the architecture,
routing decisions, controlled failures and recovery methodology.

### Reference Architecture

![AWS Transit Gateway Reference Architecture](diagrams/svg/01-reference-architecture.svg)

### Connectivity with Boundaries

![Baseline Connectivity Matrix](diagrams/svg/02-baseline-traffic-flow.svg)

### The Network Resilience Learning Loop

![Network Resilience Learning Loop](diagrams/svg/07-network-resilience-learning-loop.svg)

The learning loop emphasizes evidence before assumptions
and validates both permitted and prohibited traffic.

Explore the complete [Visual Learning Guide](diagrams/README.md).

All seven illustrations are available as editable Draw.io
sources, scalable SVG files and high-resolution PNG images.

The diagrams can be regenerated locally without AWS
credentials or deployed cloud infrastructure.
