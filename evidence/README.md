# Experimental Evidence

This directory contains the documented experimental
results and selected visual evidence from the AWS
Transit Gateway Network Resilience Lab.

**Author:** Bangaly Kaba

**Experiment date:** December 28, 2026

**AWS Region:** eu-west-1


## 1. Experimental Results

The complete experimental report includes:

- Network topology and segmentation design.
- Controlled failure injection scenarios.
- Expected and observed connectivity behavior.
- Packet-level troubleshooting findings.
- Experimental timelines.
- Terraform drift detection and recovery.
- Final validation and infrastructure cleanup.
- Experimental limitations.

Read the [Complete Experimental Report](results/EXPERIMENTS.md).

## 2. Evidence Summary

| Metric | Result |
|---|---:|
| Original screenshots collected | 43 |
| Raw evidence files collected | 48 |
| Selected publication screenshots | 12 |
| Automated connectivity test runs | 8 |
| Directional flow tests | 48 |
| ICMP and HTTP assertions | 96 |
| Assertions matching expectations | 96/96 |
| Controlled failure scenarios | 4 |
| Successful baseline recovery validations | 4 |

## 3. Visual Evidence Catalog

| ID | Evidence | Technical purpose |
|---|---|---|
| E01 | [Baseline connectivity](published/08-baseline-connectivity.png) | Intended connectivity and isolation |
| E02 | [Baseline packet capture](published/09-tcpdump-baseline.png) | Successful ICMP and TCP exchanges |
| E03 | [Return path failure](published/12-tcpdump-return-path-failure.png) | Incomplete bidirectional communication |
| E04 | [Return path recovery](published/14-tcpdump-return-path-recovery.png) | Restored TCP handshake and HTTP exchange |
| E05 | [Blackhole route](published/15-blackhole-route.png) | Longest prefix matching |
| E06 | [Unintended propagated routes](published/18b-unintended-routes.png) | Unintended route propagation |
| E07 | [Segmentation violation](published/19-segmentation-violation.png) | Loss of Production and Development isolation |
| E08 | [ICMP versus HTTP failure](published/22-icmp-vs-http-failure.png) | Network reachability versus application availability |
| E09 | [Local application health](published/23-local-application-health.png) | Application-level positive control |
| E10 | [Terraform drift detection](published/24-terraform-drift-detection.png) | Infrastructure configuration drift |
| E11 | [Final baseline](published/26-final-baseline.png) | Restored intended connectivity |
| E12 | [AWS cleanup verification](published/29b-aws-cleanup-verification.png) | Independent post-destruction resource checks |

## 4. Evidence Coverage by Experiment

| Experiment | Evidence references |
|---|---|
| Initial baseline | E01, E02 |
| Missing return path | E03, E04 |
| Blackhole route | E05 |
| Segmentation violation | E06, E07 |
| Security group failure | E08, E09, E10 |
| Final validation | E11 |
| Infrastructure cleanup | E12 |

The published screenshots are a selected subset of
the original experimental evidence.

Additional raw observations were retained locally.

## 5. Evidence Integrity

The evidence integrity manifest, when present, contains
SHA-256 checksums of the selected publication images.

From the repository root, verify the checksums using:

    cd evidence/published
    sha256sum -c ../SHA256SUMS

Matching checksums confirm that the files have not
changed relative to the recorded manifest.

Checksums do not independently establish the
authenticity of the underlying experiments.

## 6. Evidence Privacy

The following directories are intentionally excluded
from Git:

- evidence/raw/
- evidence/screenshots/
- evidence/private/

Original screenshots and raw AWS command outputs
are retained locally.

Only reviewed and appropriately sanitized evidence
should be published.

AWS credentials, session tokens, personal billing
information and other sensitive information must
never be committed.

## 7. Experimental Reproducibility

To reproduce the experiments, consult:

- [Project Overview](../README.md)
- [Hands-on Lab Instructions](../LABS.md)
- [Terraform Configuration](../terraform/)
- [Automation Scripts](../scripts/)
- [Experimental Results](results/EXPERIMENTS.md)

The original experimental infrastructure has been
destroyed. Reproduction requires a new deployment
and may incur AWS charges.

## 8. Scientific and Technical Integrity

The documentation distinguishes between:

- Directly observed experimental behavior.
- Expected network behavior.
- Automated connectivity assertions.
- Targeted manual observations.
- Experimental limitations.

The 96 automated assertions correspond to eight
complete test runs.

Complete automated failure-state matrices were not
recorded for the missing return path and blackhole
experiments.

Recorded investigation and recovery validation
windows include manual operations and testing.
They are not AWS service convergence benchmarks.

Tool versions and the tested Git revision should be
recorded when available.

Experimental results must never be fabricated.

---

**Build it. Break it. Understand it. Share it.**
