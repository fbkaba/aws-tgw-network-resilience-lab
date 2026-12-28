# AWS Transit Gateway Network Resilience Lab

## Experimental Results and Technical Findings

**Author:** Bangaly Kaba

**Role:** Architect & Technical Leader

**Experiment date:** December 28, 2026

**AWS Region:** eu-west-1

**Status:** Executed, validated and decommissioned

---

## 1. Executive Summary

This experimental lab investigates the behavior of a
segmented AWS Transit Gateway network under controlled
routing and security configuration failures.

Rather than demonstrating connectivity alone, the lab
intentionally introduces failures to explore how routing
decisions, return paths, route propagation and security
controls affect end-to-end communication.

The experiments were performed on real AWS infrastructure
provisioned using Terraform.

### Key results

| Metric | Result |
|---|---:|
| AWS resources provisioned | 51 |
| VPCs | 3 |
| Transit Gateway attachments | 3 |
| Transit Gateway route tables | 2 |
| Controlled failure scenarios | 4 |
| Automated connectivity test runs | 8 |
| Directional flow tests | 48 |
| ICMP and HTTP assertions | 96 |
| Assertions matching expectations | 96/96 |
| Unexpected automated test outcomes | 0 |
| Successful baseline recovery validations | 4 |
| AWS resources destroyed | 51 |
| Remaining Terraform-managed resources | 0 |

All 96 recorded automated assertions matched their
scenario-specific expectations.

This does not represent a 100% availability measurement.
Expected connectivity failures and intentional security
violations were part of the experimental design.

---

## 2. Experimental Environment

### Network topology

| Environment | VPC CIDR | Test instance IP |
|---|---|---|
| Production | 10.10.0.0/16 | 10.10.1.10 |
| Development | 10.20.0.0/16 | 10.20.1.10 |
| Simulated On-Premises | 10.100.0.0/16 | 10.100.1.10 |

The On-Premises environment is simulated using an AWS VPC.
It is not a physical data center or a real hybrid network.

### Transit Gateway routing design

| Route table | Associated attachments | Propagated routes |
|---|---|---|
| Spokes | Production, Development | On-Premises |
| Shared | On-Premises | Production, Development |

The design allows Production and Development to communicate
with the simulated On-Premises environment while preventing
direct communication between the two spokes.

### Technical components

- AWS Transit Gateway
- Amazon VPC
- Amazon EC2
- AWS Systems Manager
- AWS Identity and Access Management
- Terraform
- AWS CLI
- Bash
- Python HTTP service
- ICMP
- TCP port 8080
- tcpdump

Terraform defines the intended infrastructure state.

AWS CLI is used to introduce controlled configuration
changes, inspect routing behavior and restore selected
network components.

---

## 3. Validation Methodology

Each automated connectivity test run evaluates six
directional flows using two protocols:

- ICMP echo requests
- HTTP over TCP port 8080

This produces 12 assertions per complete test run.

### Experimental workflow

1. Establish a known-good baseline.
2. Define the expected failure behavior.
3. Introduce a controlled configuration change.
4. Observe the resulting connectivity behavior.
5. Inspect the relevant routing or security configuration.
6. Collect packet-level evidence where applicable.
7. Restore the intended configuration.
8. Validate the complete baseline again.

A denied connection is considered a successful assertion
when denial is the expected behavior.

### Timing methodology

The recorded timestamps represent:

- T0: recorded failure injection request time.
- T2: recorded restoration or recovery request time.
- T3: recorded recovery validation time.

The first observed failure time, T1, was not consistently
recorded across all experiments.

The investigation window is calculated as T2 minus T0.

The recovery validation window is calculated as T3 minus T2.

These windows include manual operations, investigation,
evidence collection, polling and automated testing.

They are not AWS convergence benchmarks, precise outage
durations, SLA measurements or production MTTR metrics.

---

## 4. Initial Baseline

### Objective

Validate the intended connectivity and segmentation policy
before introducing any failures.

### Observed connectivity matrix

| Source | Destination | ICMP | HTTP |
|---|---|---|---|
| Production | Development | Deny | Deny |
| Production | On-Premises | Allow | Allow |
| Development | Production | Deny | Deny |
| Development | On-Premises | Allow | Allow |
| On-Premises | Production | Allow | Allow |
| On-Premises | Development | Allow | Allow |

### Results

- Allowed assertions: 8
- Denied assertions: 4
- Matching assertions: 12/12

Packet capture demonstrated successful ICMP exchanges
and a completed TCP handshake followed by an HTTP response.

### Evidence

![Baseline connectivity](../published/08-baseline-connectivity.png)

![Baseline packet capture](../published/09-tcpdump-baseline.png)

### Key lesson

A known-good baseline must validate both intended
connectivity and intended isolation.

---

## 5. Experiment 01 - Missing Return Path

### Objective

Demonstrate the importance of bidirectional routing.

### Failure injection

Remove the Transit Gateway route for 10.0.0.0/8 from
the simulated On-Premises VPC route table.

### Expected behavior

Communications between the spokes and On-Premises are
expected to fail because the required bidirectional
routing path is no longer available.

Production-to-Development isolation remains expected.

The complete expected matrix contains 12 denied assertions.

### Observed behavior

Direct Production-to-On-Premises testing demonstrated:

- ICMP requests timed out.
- HTTP connections timed out.
- ICMP echo requests reached the destination instance.
- ICMP echo replies were emitted by the destination.
- TCP SYN packets reached the destination.
- TCP SYN-ACK packets were emitted repeatedly.
- The TCP handshake did not complete.

### Root cause

The destination host received traffic and attempted
to respond, but the intended return route through
Transit Gateway had been removed.

The packet capture demonstrates host-level receipt
and response generation. It does not independently
identify the exact downstream packet drop location.

### Blast radius

The directly observed impact was loss of connectivity
from Production to On-Premises.

The broader expected impact includes bidirectional
communications between both spokes and On-Premises.

A complete automated failure-state matrix was not recorded.

### Recovery

Restore the 10.0.0.0/8 route through Transit Gateway.

The subsequent complete baseline test matched all
12 expected assertions.

### Experimental timeline

| Event | UTC |
|---|---|
| Injection request | 10:13:52 |
| Restoration request | 10:26:03 |
| Recovery validated | 10:37:53 |
| Investigation window | 12m 11s |
| Recovery validation window | 11m 50s |

### Evidence

![Missing return path packet capture](../published/12-tcpdump-return-path-failure.png)

![Restored bidirectional communication](../published/14-tcpdump-return-path-recovery.png)

### Key lesson

Successful packet delivery does not guarantee
successful end-to-end communication.

---

## 6. Experiment 02 - Blackhole Route

### Objective

Demonstrate how longest prefix matching affects
Transit Gateway forwarding decisions.

### Failure injection

Create a static blackhole route for 10.100.1.0/24
in the Spokes Transit Gateway route table.

The propagated route for 10.100.0.0/16 remains present.

### Expected behavior

The more specific /24 route takes precedence over
the broader /16 route for matching destinations.

Traffic toward the On-Premises test instance is
therefore expected to be discarded.

### Observed behavior

Direct Production-to-On-Premises testing demonstrated:

- ICMP requests timed out.
- HTTP connections timed out.
- The static blackhole route was present.
- The broader propagated route remained present.

No matching packets were displayed by tcpdump during
the destination-side failure capture.

The capture reported packets received by the filter,
so this observation is not absolute proof that no
matching packets reached the host.

### Root cause

Longest prefix matching selected the more specific
blackhole route for the tested destination.

The existence of a valid broader route did not
guarantee that it would be selected.

### Blast radius

The directly observed impact was loss of connectivity
from Production to the On-Premises test instance.

The expected impact extends to matching destinations
within 10.100.1.0/24 for traffic using the Spokes table,
including return traffic toward the affected instance.

The complete failure-state matrix was not tested
automatically.

### Recovery

Delete the static blackhole route.

Verify that the intended propagated route remains
available and repeat the complete baseline test.

All 12 recovery assertions matched expectations.

### Experimental timeline

| Event | UTC |
|---|---|
| Injection request | 10:39:54 |
| Restoration request | 10:46:44 |
| Recovery validated | 10:52:41 |
| Investigation window | 6m 50s |
| Recovery validation window | 5m 57s |

### Evidence

![More specific blackhole route](../published/15-blackhole-route.png)

### Key lesson

A valid route does not necessarily mean that it is
the route selected for a particular destination.

---

## 7. Experiment 03 - Segmentation Violation

### Objective

Demonstrate how unintended route propagation can
compromise network isolation.

### Failure injection

Enable Production and Development attachment
propagation into the Spokes route table.

### Observed behavior

The Spokes route table now contains propagated routes
for all three VPC CIDRs.

Production and Development become mutually reachable.

### Results

| Metric | Baseline | Failure |
|---|---:|---:|
| Allowed assertions | 8 | 12 |
| Denied assertions | 4 | 0 |
| Matching assertions | 12/12 | 12/12 |

Four previously denied assertions became allowed:

- Production to Development ICMP
- Production to Development HTTP
- Development to Production ICMP
- Development to Production HTTP

### Root cause

Unintended route propagation introduced reachability
between environments that were intended to remain isolated.

The attachment associations did not need to change.

### Blast radius

Both directions of Production-to-Development
communication became available for the tested protocols.

This represents a security policy violation rather
than an availability failure.

### Recovery

Disable Production and Development propagation into
the Spokes route table.

Verify the intended routing configuration and repeat
the complete baseline test.

All 12 recovery assertions matched expectations.

### Experimental timeline

| Event | UTC |
|---|---|
| Injection request | 10:57:03 |
| Restoration request | 11:05:45 |
| Recovery validated | 11:13:55 |
| Investigation window | 8m 42s |
| Recovery validation window | 8m 10s |

### Evidence

![Unintended propagated routes](../published/18b-unintended-routes.png)

![Segmentation violation](../published/19-segmentation-violation.png)

### Key lesson

More connectivity can mean less security.

Network validation must include negative tests
that verify prohibited communication remains blocked.

---

## 8. Experiment 04 - Security Group Failure

### Objective

Differentiate network reachability from application
availability and demonstrate Terraform drift recovery.

### Failure injection

Remove the inbound TCP port 8080 rule from the
On-Premises instance security group.

The ICMP rule remains unchanged.

### Observed behavior

- Production-to-On-Premises ICMP succeeds.
- Production-to-On-Premises HTTP fails.
- Development-to-On-Premises ICMP succeeds.
- Development-to-On-Premises HTTP fails.
- The HTTP service remains active locally.
- The application listens on TCP port 8080.
- A local HTTP request returns HTTP 200.

### Observed connectivity matrix

| Source | Destination | ICMP | HTTP |
|---|---|---|---|
| Production | Development | Deny | Deny |
| Production | On-Premises | Allow | Deny |
| Development | Production | Deny | Deny |
| Development | On-Premises | Allow | Deny |
| On-Premises | Production | Allow | Allow |
| On-Premises | Development | Allow | Allow |

### Results

- Allowed assertions: 6
- Denied assertions: 6
- Matching assertions: 12/12

### Root cause

The missing inbound security group rule prevented
new HTTP connections to the On-Premises instance.

The local application remained operational.

### Blast radius

Two previously allowed HTTP assertions became denied.

ICMP reachability and the intended Production-to-
Development isolation remained unchanged.

### Terraform drift detection

Terraform identified the missing security group rule
as a deviation from the intended configuration.

The recovery plan reported:

    Plan: 1 to add, 0 to change, 0 to destroy.

Terraform apply recreated the missing rule:

    Apply complete! Resources:
    1 added, 0 changed, 0 destroyed.

The complete baseline test subsequently matched
all 12 expected assertions.

### Experimental timeline

| Event | UTC |
|---|---|
| Injection request | 11:17:28 |
| Terraform recovery start | 11:42:25 |
| Recovery validated | 11:48:13 |
| Investigation window | 24m 57s |
| Recovery validation window | 5m 48s |

### Evidence

![ICMP versus HTTP failure](../published/22-icmp-vs-http-failure.png)

![Local application health](../published/23-local-application-health.png)

![Terraform drift detection](../published/24-terraform-drift-detection.png)

### Key lesson

Ping is not an application health check.

Infrastructure as Code can provide a reliable
configuration recovery mechanism when drift is
detected and the intended state is correctly defined.

---

## 9. Quantitative Results

### Automated connectivity validation

| Test execution | Allowed | Denied | Matched |
|---|---:|---:|---:|
| Initial baseline | 8 | 4 | 12/12 |
| Return path recovery | 8 | 4 | 12/12 |
| Blackhole recovery | 8 | 4 | 12/12 |
| Segmentation violation | 12 | 0 | 12/12 |
| Segmentation recovery | 8 | 4 | 12/12 |
| Security group failure | 6 | 6 | 12/12 |
| Security group recovery | 8 | 4 | 12/12 |
| Final baseline | 8 | 4 | 12/12 |
| Total | 66 | 30 | 96/96 |

### Failure-state evidence coverage

| Scenario | Expected full matrix | Observed coverage |
|---|---|---|
| Initial baseline | 8 allow, 4 deny | Complete |
| Missing return path | 12 deny | Targeted manual tests |
| Blackhole route | 12 deny | Targeted manual tests |
| Segmentation violation | 12 allow | Complete |
| Security group failure | 6 allow, 6 deny | Complete |
| Final baseline | 8 allow, 4 deny | Complete |

Manual failure-state tests are not included in the
96 automated assertion total.

---

## 10. Experimental Timeline

All timestamps are expressed in UTC.

| Experiment | Investigation | Recovery validation | Total |
|---|---:|---:|---:|
| Missing return path | 12m 11s | 11m 50s | 24m 01s |
| Blackhole route | 6m 50s | 5m 57s | 12m 47s |
| Segmentation violation | 8m 42s | 8m 10s | 16m 52s |
| Security group failure | 24m 57s | 5m 48s | 30m 45s |
| Total | 52m 40s | 31m 45s | 1h 24m 25s |

### Overall lab timeline

| Event | UTC |
|---|---|
| Deployment started | 08:29:36 |
| Initial baseline test started | 09:46:11 |
| First failure injection | 10:13:52 |
| Last experiment recovery validated | 11:48:13 |
| Final baseline test started | 11:49:56 |
| Destruction started | 12:00:05 |
| Last recorded destruction timestamp | 12:12:36 |
| Independent cleanup verification | 12:36:08 |

The interval between deployment start and the last
recorded destruction timestamp was 3h 43m.

These measurements describe the experimental workflow,
not AWS service performance.

---

## 11. Final Validation

The final complete connectivity test confirmed:

- 8 allowed assertions.
- 4 denied assertions.
- 12/12 assertions matching the initial baseline.

A final Terraform plan reported no changes.

The initial and final network snapshots were compared
after excluding their timestamp headers.

The comparison showed no differences within the
captured routing, association and propagation state.

This does not imply that every AWS resource attribute
remained identical. The restored security group rule,
for example, was recreated.

### Evidence

![Final baseline validation](../published/26-final-baseline.png)

---

## 12. Infrastructure Cleanup

All 51 Terraform-managed resources were destroyed.

Terraform state verification confirmed that no
managed resources remained.

Independent AWS CLI checks confirmed:

- No remaining non-terminated tagged lab instances.
- No remaining tagged lab EBS volumes.
- No remaining tagged lab VPCs.
- No non-deleted attachments for the lab Transit Gateway.
- No unattached EBS volumes in the checked region.

The Transit Gateway was also observed in the Deleted
state through the AWS console.

These checks cover the inspected resource categories.
They are not an exhaustive audit of the AWS account.

### Evidence

![AWS cleanup verification](../published/29b-aws-cleanup-verification.png)

---

## 13. Systematic Troubleshooting Framework

The experiments suggest the following reusable
network troubleshooting methodology.

### Step 1 - Define the expected flow

Identify source, destination, protocol, port and
intended security policy.

### Step 2 - Inspect source VPC routing

Verify the selected destination route and next hop.

### Step 3 - Inspect Transit Gateway routing

Identify the ingress attachment association,
relevant route table and selected destination route.

Check longest prefix matching and blackhole routes.

### Step 4 - Validate the return path

Confirm that the destination has a valid route
back toward the source.

### Step 5 - Inspect security controls

Review security groups, network ACLs and host
firewall configuration as applicable.

### Step 6 - Validate application health

Confirm that the application is running, listening
on the expected port and responding locally.

Use packet capture where necessary to distinguish
network delivery from application behavior.

### Step 7 - Restore and revalidate

Restore the intended configuration.

Validate both positive and negative connectivity
expectations.

Where Infrastructure as Code is used, verify that
the restored infrastructure matches its intended state.

---

## 14. Limitations and Conclusions

### Experimental limitations

- The On-Premises environment is simulated by a VPC.
- Real Site-to-Site VPN and BGP were not evaluated.
- The architecture is a single-region educational lab.
- Multi-AZ resilience was not evaluated.
- Tests cover ICMP and HTTP on TCP port 8080.
- Complete automated failure-state matrices were not
  recorded for the return path and blackhole experiments.
- Packet capture observations are limited to the
  monitored interfaces and capture windows.
- Recorded recovery windows include human operations
  and validation time.
- AWS service convergence and production MTTR were
  not measured.
- Actual AWS billing costs were not independently
  established by this experimental report.

### Conclusions

This lab demonstrates that reliable network
troubleshooting requires more than checking whether
a destination responds to ping.

The experiments highlight four complementary
principles:

1. Bidirectional routing is essential.
2. Route selection matters more than route presence.
3. Connectivity must respect segmentation policies.
4. Network reachability does not guarantee
   application availability.

Combining controlled failure injection, packet-level
observations, automated validation and Infrastructure
as Code provides a practical approach to understanding
and recovering network behavior.

The goal is not simply to build a working network,
but to understand why it works, why it fails and how
to restore it with confidence.

**Build it. Break it. Understand it. Share it.**
