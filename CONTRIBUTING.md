# Contributing

Thank you for your interest in the AWS Transit Gateway
Network Resilience Lab.

This project promotes practical, reproducible and
evidence-based AWS networking education.

## Ways to Contribute

- Report technical inaccuracies.
- Improve documentation and architecture diagrams.
- Suggest additional networking experiments.
- Improve Terraform and Bash automation.
- Share troubleshooting insights.
- Report security, cost or reproducibility concerns.

## Contribution Principles

Contributions should prioritize:

1. Technical accuracy.
2. Educational clarity.
3. Reproducibility.
4. Security-conscious design.
5. Cost awareness.
6. Transparent experimental evidence.

## Reporting Issues

Include the affected component, Git revision, tool versions,
expected behavior, observed behavior and reproduction steps.

Provide sanitized diagnostic output where appropriate.

Never disclose credentials, account identifiers, Terraform
state, saved plans or sensitive infrastructure information.

## Submitting Changes

1. Fork the repository.
2. Create a dedicated branch.
3. Make focused and documented changes.
4. Perform relevant validation checks.
5. Submit a pull request explaining the change.

## Local Validation

Run these checks before submitting changes:

    terraform -chdir=terraform init -backend=false
    terraform -chdir=terraform fmt -check -recursive
    terraform -chdir=terraform validate

    for script in scripts/*.sh; do
      bash -n "$script" || exit 1
    done

    git diff --check

These checks do not require deploying AWS infrastructure.

## Experimental Integrity

Distinguish static validation, expected behavior,
observed AWS behavior and untested assumptions.

Do not claim live validation unless the relevant
experiments have actually been performed.

Preserve historical experimental evidence.

## Safety and Cost

Run failure experiments only in dedicated AWS sandboxes.
Never introduce these failures into production networks.

Review AWS pricing and destroy temporary infrastructure
after completing experiments.

## Licensing

Contributions may be distributed under the project's
MIT License.

Only contribute material that you have the right to share.

See [LICENSE](LICENSE) for details.

## Community Values

Be respectful, constructive and technically rigorous.

The objective is to help the community understand networking.

Build it. Break it. Understand it. Share it.
