# selfcert-example

A personal open source experiment in Continuous Compliance and Compliance as Code.  
This proof of concept explores how activities supporting self-certification against ISO/IEC 5230:2020 and ISO/IEC 18974:2023 might be integrated into CI/CD pipelines. The primary objective is to investigate the feasibility of such workflows rather than to provide a comprehensive or production-ready compliance solution. 

The policies and artifacts are intended solely to explore workflow feasibility, not to demonstrate operational suitability or quality. This project makes no claim of conformance or regulatory compliance. CRA-inspired workflows illustrate possible implementation approaches. 

To try the approach in your own project, use the language-independent [kit](https://github.com/self-assessment-automation/kit). It adds a policy, procedures and records to a project without changing its code or build, and evaluates all 69 checklist items into a Gemara Evaluation Log in three steps.

This repository is one of three:

| Repository | Role |
| --- | --- |
| [kit](https://github.com/self-assessment-automation/kit) | Checklist catalogs, evaluator, templates and the reusable workflow. Included here as the `kit/` submodule; clone with `--recurse-submodules`. |
| [pvtr-selfassess](https://github.com/self-assessment-automation/pvtr-selfassess) | Privateer plugin that evaluates from the Gemara Policy and review logs. CI here compares its results with the kit's. |
| selfcert-example | This Rust sample project, which uses the kit and keeps its own records and technical checks. |
| [lab](https://github.com/self-assessment-automation/lab) | Research records of the experiment: design, roadmap, status, findings and feedback drafts. |

How the four repositories and the Gemara documents fit together is shown in [self-assessment-automation/lab](https://github.com/self-assessment-automation/lab#how-the-repositories-fit-together).

[![CI](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml)

## Current results

On 2026-12-03 the evaluation of `main` reported 67 of the 69 checklist items `Passed`: 33 of 34 for ISO/IEC 5230 and 34 of 35 for ISO/IEC 18974. The two remaining items are the completeness affirmations. They stay `Needs Review` because the maintainer has not affirmed conformance, and the decision remains `NOT_DECLARED`. Each evaluation of `main` is signed, and its records are kept on the [`evidence` branch](https://github.com/TakashiNinjouji/selfcert-example/tree/evidence). A `Passed` item means that the recorded review and the linked checks meet the evaluator's rules. It does not establish conformance. [Signed run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47012383073) · [Verify the evidence](docs/VERIFY-EVIDENCE.md) · [Figures and sources](https://github.com/self-assessment-automation/lab/blob/main/IMPLEMENTATION-STATUS.md#current-figures)

## Architecture


### Overview

The application is deliberately trivial. The subject of the experiment is the compliance pipeline around it. The diagram maps the pipeline to the Gemara layer model. Solid boxes and arrows show what is implemented, and dashed ones show planned work. Thick borders mark native Gemara documents that the evaluation uses, and "local" marks project-specific formats. L1, L3, L6 and L7 are also exported to experimental Gemara documents for reference.

```mermaid
flowchart LR
    subgraph define["Define"]
        direction TB
        OC["OpenChain 5230 + 18974<br/>34 + 35 checklist questions"]
        L1["L1 Guidance · local<br/>+ Gemara export, experimental"]
        L2["L2 Catalogs · Gemara<br/>controls, threats, SBOM quality"]
        L3["L3 Policy · local<br/>+ Gemara export, experimental"]
        OC --> L1 --> L2 --> L3
    end
    subgraph act["Act"]
        direction TB
        T["L4 Technical · CI<br/>build, REUSE, advisories, SBOMs"]
        H["L4 Human · records<br/>reviews, participants, operations"]
        M["Supply and monitoring records<br/>evidence branch"]
        T ~~~ H ~~~ M
    end
    subgraph evaluate["Evaluate"]
        direction TB
        L5["L5 Evaluation Logs · Gemara<br/>checklist, technical, SBOM quality"]
        L6["L6 Enforcement · local<br/>+ Gemara export, experimental"]
        L5 --> L6
    end
    subgraph attest["Attest"]
        direction TB
        X["CDXA export<br/>CycloneDX 1.7"]
        L7["L7 Audit · signed evaluation<br/>+ Gemara Audit Log, experimental"]
        D["Authorized declaration"]
        X --> L7 -.-> D
    end
    L3 --> T & H
    T & H & M --> L5
    L5 --> X
    classDef gemara stroke-width:3px;
    classDef planned stroke-dasharray: 5 5;
    class L2,L5 gemara;
    class D planned;
```

### Components

| Component | Role | Location |
| --- | --- | --- |
| Sample application | Rust CLI that serves as the subject of evidence collection | [src/](src), [Cargo.lock](Cargo.lock) |
| Policy (hypothetical) | Policy text and machine-readable parameters for the experiment | [POLICY.md](POLICY.md), [policies/automation.json](policies/automation.json) |
| Reusable kit | Gemara guidance and control catalogs, evaluator, templates, `init` and a reusable workflow that other projects can reuse | [kit/](https://github.com/self-assessment-automation/kit), [selfcert.yml](https://github.com/self-assessment-automation/kit/blob/main/.github/workflows/selfcert.yml) |
| Checklist mapping | Project evidence and technical checks for each of the 69 kit entries | [compliance/checklist.json](compliance/checklist.json), [selfcert.json](selfcert.json) |
| Gemara Control Catalogs | Six technical controls and 69 checklist controls | [compliance/gemara-controls.json](compliance/gemara-controls.json), [kit/controls/](https://github.com/self-assessment-automation/kit/tree/main/controls) |
| Gemara reference exports | Guidance Catalog, Policy and Enforcement Log | [kit/guidance/](https://github.com/self-assessment-automation/kit/tree/main/guidance), [kit/export/gemara.py](https://github.com/self-assessment-automation/kit/blob/main/export/gemara.py) |
| Gemara SBOM quality and threats | SBOM quality controls and log, capabilities and threats from the threat review | [scripts/gemara_sbom.py](scripts/gemara_sbom.py), [scripts/gemara_threats.py](scripts/gemara_threats.py) |
| Review records | Maintainer answers, rationale and digests of reviewed evidence | [compliance/records/](compliance/records) |
| Technical checks | Build, REUSE, license, advisory, SBOM and binary checks | [scripts/run_checks.py](scripts/run_checks.py) |
| SBOM generation | SPDX 3.0.1 source and build SBOMs, SHACL validation | [scripts/export.py](scripts/export.py), [scripts/binary.py](scripts/binary.py), [scripts/validate.py](scripts/validate.py) |
| SBOM consistency | Comparison of SBOM claims with build evidence | [scripts/sbom_quality.py](scripts/sbom_quality.py) |
| Checklist evaluation | Evaluation of review records and technical results per entry | [scripts/assess_checklist.py](scripts/assess_checklist.py) |
| Decision | Fail-closed readiness, declaration and release status | [scripts/decision.py](scripts/decision.py) |
| Supply and monitoring records | Append-only record of each supply event and monitoring run, read by the `supply` and `monitor` checks | [scripts/supply_records.py](scripts/supply_records.py), [`evidence` branch](https://github.com/TakashiNinjouji/selfcert-example/tree/evidence) |
| CDXA export | CycloneDX 1.7 attestations for all 69 items, validated against the pinned schema | [kit/export/cdxa.py](https://github.com/self-assessment-automation/kit/blob/main/export/cdxa.py) |
| Signing and verification | GitHub artifact attestation of each evaluation of `main`, and a verifier for third parties | [scripts/verify_evidence.py](scripts/verify_evidence.py), [docs/VERIFY-EVIDENCE.md](docs/VERIFY-EVIDENCE.md) |
| Pipeline | Triggers, gates, evidence upload and draft release jobs | [.github/workflows/ci.yml](.github/workflows/ci.yml) |

                                                        
## Run the experiment

Use x86-64 Linux with rustup, Python 3.12.14, Go 1.26.11, Git, curl, binutils, a C toolchain and jq. CI uses Ubuntu 24.04. The bootstrap uses `rust-toolchain.toml`, `Cargo.lock` and `requirements-dev.txt`. Run these commands at the repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
bash scripts/bootstrap-ci.sh
python -m unittest discover -s tests -v
python scripts/run_checks.py
jq -e 'length == 6 and all(.[]; .exit == 0)' output/technical-results.json
python scripts/assess_checklist.py
python scripts/sbom_quality.py
python scripts/decision.py > output/decision.json
```

Inspect `output/technical-results.json`, `output/sbom-quality.json` and `output/readiness.json`. GitHub Actions also validates the Gemara catalogs and evaluation logs and uploads `compliance-evidence` on success. It can upload `ci-diagnostics` when a failure produces diagnostic files. RustSec advisory data is refreshed at evaluation time. The schedule evaluates the checked-out revision. When the schedule does not run, the maintainer can start the same monitoring by hand on `main`. [Verified implementation status](https://github.com/self-assessment-automation/lab/blob/main/IMPLEMENTATION-STATUS.md)
## Start here

| Read | For |
| --- | --- |
| [Current results](#current-results) and the [CI runs](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml) | What the evaluation of `main` reports |
| [VERIFY-EVIDENCE.md](docs/VERIFY-EVIDENCE.md) | Verifying a signed evaluation from the evidence branch |
| [POLICY.md](POLICY.md) and [compliance/](compliance) | The adopted policy, procedures and review records |
| [kit](https://github.com/self-assessment-automation/kit) | Applying the same approach to another project |

The design, plans, verified progress, findings and Gemara feedback drafts
of the experiment are kept in
[self-assessment-automation/lab](https://github.com/self-assessment-automation/lab), where
they were moved from `docs/` with their history on 2026-12-03.

## Feedback and contributions

Feedback is welcome on the information models, assessment methods, automation boundaries, interoperability and the limitations identified so far. For public issues, include the commit or CI run and the steps to reproduce. Follow the DCO and REUSE requirements when contributing, and use the private reporting process for vulnerabilities. [Issues](https://github.com/TakashiNinjouji/selfcert-example/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Licensed under [Apache-2.0](LICENSE). Copyright 2026 selfcert-example contributors. The kit in `kit/` is the [kit](https://github.com/self-assessment-automation/kit) submodule, licensed under Apache-2.0 with its templates and examples dedicated to the public domain under CC0-1.0; see its README.

OpenChain is a trademark of the Linux Foundation. This project is not
affiliated with or endorsed by the OpenChain Project, the Gemara project
or the Privateer project.
