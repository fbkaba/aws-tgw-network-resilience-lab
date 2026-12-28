# Experimental Environment and Version Traceability

## Experiment Metadata

| Attribute | Value |
|---|---|
| Author | Bangaly Kaba |
| Experiment date | December 28, 2026 |
| AWS Region | eu-west-1 |
| Execution environment | WSL 2 |
| Architecture | linux_amd64 |
| Operating system | Ubuntu 24.04.5 LTS |

## Tool Versions

Versions recorded on December 28, 2026.

| Tool | Version |
|---|---|
| Terraform | 1.17.3 |
| Terraform AWS Provider | 6.75.0 |
| AWS CLI | 2.44.8 |
| AWS Session Manager Plugin | 1.2.936.0 |
| Git | 2.43.0 |
| GitHub CLI | 2.45.0 |
| Bash | 5.2.21 |
| jq | 1.7 |

## Git Traceability

| Attribute | Value |
|---|---|
| Branch | main |
| Infrastructure revision | 2d4cff4747380ec5dc2006b5f04f8e2deb350921 |
| Infrastructure tag | v0.1.0 |
| Provider version constraint | ~> 6.0 |
| Locked AWS provider version | 6.75.0 |

The v0.1.0 tag identifies the initial validated and
planned infrastructure configuration.

The post-experiment Git inspection found no tracked
changes to the Terraform configuration or automation
scripts relative to this revision.

The Terraform provider dependency lock file is
version-controlled to support reproducibility.

Tool versions were collected after the experiments.
The Git inspection establishes the current tracked
source state, rather than a cryptographic record
of every command executed during the experiments.

## Repository

https://github.com/fbkaba/aws-tgw-network-resilience-lab

## Related Documentation

- [Experimental Results](EXPERIMENTS.md)
- [Evidence Catalog](../README.md)
- [Terraform Configuration](../../terraform/)
- [Automation Scripts](../../scripts/)
