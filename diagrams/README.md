# Network Resilience — Visual Learning Guide

**Author:** Bangaly Kaba

**Experimental reference:** v0.2.0

**Region:** eu-west-1

## Purpose

This collection of diagrams supports the AWS Transit Gateway
Network Resilience Lab through visual explanations of network
architecture, routing decisions, controlled failures,
security boundaries and infrastructure recovery.

The illustrations are based on experiments performed on
AWS on December 28, 2026.

## 01 — Reference Architecture

![Reference Architecture](svg/01-reference-architecture.svg)

Understand VPC attachments, route table associations,
route propagation and explicit network segmentation.

The on-premises environment is simulated using an AWS VPC.
No Site-to-Site VPN, Direct Connect or BGP is involved.

## 02 — Baseline Traffic Flow

![Baseline Traffic Flow](svg/02-baseline-traffic-flow.svg)

Understand the expected connectivity policy before
introducing any controlled failure.

Six directional flows and twelve protocol-level assertions
establish the initial baseline.

## 03 — Missing Return Path

![Missing Return Path](svg/03-missing-return-path.svg)

Understand why successful forward packet delivery does
not guarantee successful bidirectional communication.

The dashed red arrow represents the intended but failing
return path, not an observed end-to-end packet trajectory.

The exact downstream packet loss location was not established.

## 04 — Longest Prefix Match and Blackhole Route

![Longest Prefix Match](svg/04-longest-prefix-blackhole.svg)

Understand why a more-specific /24 blackhole route
takes precedence over a propagated /16 route.

Packet capture observations are interpreted within
the limitations of the capture counters.

## 05 — Unintended Route Propagation

![Unintended Propagation](svg/05-unintended-propagation.svg)

Understand how two unintended route propagations can
remove the intended routing isolation between environments.

The observed connectivity results apply to the tested
ICMP and HTTP traffic.

## 06 — Security Group Failure and Terraform Recovery

![Security Group Recovery](svg/06-security-group-terraform-recovery.svg)

Distinguish network reachability, security policy,
application health and infrastructure drift.

Understand how Terraform restores the missing
security group ingress rule.

## 07 — Network Resilience Learning Loop

![Network Resilience Learning Loop](svg/07-network-resilience-learning-loop.svg)

A practical learning framework used in this project:

1. Build
2. Break
3. Observe
4. Understand
5. Restore
6. Validate

The framework emphasizes evidence before assumptions
and validation of both permitted and prohibited traffic.

## Available Formats

| Format | Directory | Purpose |
|---|---|---|
| Draw.io | source/ | Editable diagram files |
| SVG | svg/ | Scalable web illustrations |
| PNG | png/ | Articles, presentations and social sharing |

## Regenerating the Diagrams

Reference environment:

- Python 3.12.3
- CairoSVG 2.7.1
- DejaVu Sans
- Ubuntu 24.04

Install dependencies on Ubuntu:

```bash
sudo apt install python3-cairosvg libxml2-utils fonts-dejavu-core
```

From the repository root:

```bash
python3 diagrams/generate_diagrams.py
```

Validate XML structure:

```bash
for f in diagrams/source/*.drawio diagrams/svg/*.svg; do
  xmllint --noout "$f" || exit 1
done
```

Diagram generation does not require AWS credentials
or deployed cloud infrastructure.

## Experimental Traceability

- [Project overview](../README.md)
- [Hands-on lab guide](../LABS.md)
- [Experimental results](../evidence/results/EXPERIMENTS.md)
- [Experimental environment](../evidence/results/ENVIRONMENT.md)
- [Evidence catalog](../evidence/README.md)

The diagrams summarize experimental findings.
They complement, but do not replace, the underlying evidence.

## License

The project illustrations are distributed under the
repository's [MIT License](../LICENSE).

These are project-created educational illustrations,
not official AWS architecture diagrams.

---

**Evidence before assumptions.**

**Build it. Break it. Understand it. Share it.**
