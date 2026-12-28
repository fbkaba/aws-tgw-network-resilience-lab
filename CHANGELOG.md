# Changelog

Notable changes to the AWS Transit Gateway Network
Resilience Lab are documented here.

The project uses Semantic Versioning as a release convention.

## [Unreleased]

## [0.3.0] - 2026-12-28

### Added

- Seven project-created educational diagrams covering:
  - AWS Transit Gateway reference architecture.
  - Baseline connectivity and network segmentation.
  - Missing return path troubleshooting.
  - Longest prefix match and blackhole routing.
  - Unintended route propagation.
  - Security group failure and Terraform recovery.
  - Network Resilience Learning Loop.
- Editable Draw.io sources, scalable SVG illustrations
  and high-resolution PNG images.
- Python-based diagram generation for local reproducibility.
- Dedicated Visual Learning Guide.
- Diagram regeneration and validation instructions.

### Changed

- Enhanced the main README with architecture,
  connectivity and troubleshooting illustrations.
- Improved visual explanations of experimental findings.
- Clarified the distinction between observed packet
  behavior and inferred network behavior.

### Validated

- Seven diagrams across three graphical formats.
- Fourteen successful XML structure validations.
- Twenty-one identical SHA-256 checksums across
  successive generations in the reference environment.
- Thirty-five local Markdown link checks passed.
- Experimental Terraform and Bash source logic preserved.

### Experimental reference

The illustrations document the live AWS experiments
recorded in v0.2.0. No additional AWS deployment was
required for this release.

## [0.2.0] - 2026-12-28

### Added

- Comprehensive project README.
- Eight-module hands-on troubleshooting guide.
- Detailed experimental results report.
- Visual evidence catalog.
- Twelve selected experimental screenshots.
- SHA-256 evidence integrity manifest.
- Experimental environment and Git traceability documentation.
- MIT License.
- Community contribution guidelines.
- Security policy.
- Changelog.

### Changed

- Updated documentation to reflect live AWS experiments.
- Distinguished observed results from expected behavior.
- Expanded operational readiness instructions.
- Expanded security, cost and cleanup guidance.
- Made standalone Bash scripts executable without
  changing their experimental logic.
- Excluded original screenshots from Git tracking.

### Experimental Validation

Experiments conducted on December 28, 2026, in eu-west-1.

- 51 Terraform-managed resources initially created.
- Three VPCs connected through AWS Transit Gateway.
- Two explicitly configured TGW route tables.
- Four controlled failure scenarios investigated.
- Eight complete automated connectivity matrix runs.
- 48 directional flow tests.
- 96 automated connectivity assertions.
- 96 out of 96 assertions matched expected outcomes.
- 66 allowed and 30 denied outcomes.
- All four failure scenarios recovered.
- Final baseline connectivity validated.
- Final Terraform plan reported no changes.
- Initial and final captured routing states matched.
- All 51 managed resources destroyed.

The failure phases of the missing return path and
blackhole experiments used targeted manual tests.

Their complete automated failure matrices were not
recorded and are excluded from the assertion totals.

The infrastructure source revision associated with
the experimental run is:

2d4cff4747380ec5dc2006b5f04f8e2deb350921

Post-experiment inspection found no tracked source
content changes relative to this revision.

### Known Limitations

- Single Availability Zone architecture.
- Simulated On-Premises environment.
- No actual VPN or BGP implementation.
- Manual Systems Manager readiness verification.
- Dynamic Amazon Linux AMI selection.
- Limited classification of connectivity errors.
- No production performance or availability benchmarking.

## [0.1.0]

Initial infrastructure foundation.

### Added

- Terraform configuration for three VPCs.
- AWS Transit Gateway and two route tables.
- Explicit attachment associations and propagations.
- EC2-based HTTP test endpoints.
- Systems Manager administration.
- Connectivity validation scripts.
- Application preflight and network snapshot scripts.
- Initial lab instructions and article draft.
- Terraform provider dependency lock file.

### Validation

- Terraform formatting completed.
- Terraform configuration validated.
- Deployment plan reviewed.

The v0.1.0 tag was created before live AWS experimentation.
It represents the initial validated and planned configuration,
not a completed experimental release.

[Unreleased]: https://github.com/fbkaba/aws-tgw-network-resilience-lab/compare/v0.2.0...main
[0.1.0]: https://github.com/fbkaba/aws-tgw-network-resilience-lab/tree/v0.1.0

[0.2.0]: https://github.com/fbkaba/aws-tgw-network-resilience-lab/compare/v0.1.0...v0.2.0

[0.3.0]: https://github.com/fbkaba/aws-tgw-network-resilience-lab/compare/v0.2.0...v0.3.0
