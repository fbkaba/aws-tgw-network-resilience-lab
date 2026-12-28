# Security Policy

## Project Scope

This project is an educational AWS networking sandbox,
not a production reference architecture.

The experiments intentionally introduce routing failures,
segmentation violations and application disruptions.

## Security Design

- Explicit Transit Gateway routing configuration.
- No public inbound SSH rules.
- No public inbound HTTP rules.
- Systems Manager-based administration.
- Mandatory IMDSv2.
- Encrypted EC2 root volumes.

## Educational Trade-offs

- Public IPv4 addresses for outbound connectivity.
- Broad private ICMP and TCP 8080 ingress rules.
- Unrestricted outbound security group traffic.
- HTTP test service without TLS or authentication.
- Single Availability Zone deployment.

These choices should not be adopted unchanged for
production workloads.

## Safe Usage

- Use a dedicated AWS sandbox.
- Prefer temporary credentials and scoped IAM roles.
- Verify your AWS account and region.
- Review Terraform plans before applying them.
- Introduce one controlled failure at a time.
- Restore and validate the baseline after each experiment.
- Destroy temporary resources when finished.

## Sensitive Information

Never commit or publicly disclose:

- AWS access keys or session tokens.
- Passwords or private keys.
- Terraform state files.
- Saved Terraform plans.
- Sensitive AWS account information.
- Unreviewed diagnostic logs or screenshots.
- Confidential infrastructure diagrams.

Review all experimental evidence before publication.

SHA-256 checksums verify file integrity relative to
the manifest, not confidentiality or authenticity.

## Reporting Security Concerns

For non-sensitive security improvements, open a GitHub issue.

For sensitive vulnerabilities, use GitHub private
vulnerability reporting if enabled.

Otherwise, request a private communication channel
without disclosing sensitive details publicly.

Never test infrastructure without authorization.

## Maintenance

This is a community educational project.

No formal security support agreement, response-time
guarantee or production service-level agreement is provided.

Responsible disclosure and constructive feedback are welcome.
