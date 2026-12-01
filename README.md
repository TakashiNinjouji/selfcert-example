# selfcert-example

A personal, open source proof of concept by Takashi Ninjouji. It explores how activities supporting ISO/IEC 5230:2020 and ISO/IEC 18974:2023 self-certification can run in a CI/CD pipeline. The experiment prioritizes an executable workflow over production completeness. The scope includes source distribution and one Rust executable targeting `x86_64-unknown-linux-gnu`. [OpenChain license compliance](https://openchainproject.org/license-compliance) · [OpenChain security assurance](https://openchainproject.org/security-assurance)

The policies are illustrative and were written for this experiment. The software, SBOMs, policies, assessment rules and related artifacts have yet to undergo a comprehensive assessment of operational suitability, accuracy, completeness or quality. The project is independent of the author's employer. The repository makes no declaration of conformance or claim of regulatory compliance. The CRA-inspired workflow is a deadline simulation with synthetic events and makes no claim of CRA compliance. [Policy](POLICY.md) · [Declaration status](compliance/DECLARATION.md)

[![CI](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml)

## Continuous compliance and compliance as code

In this experiment, **continuous compliance** means rerunning selected checks as code and dependencies change, keeping evidence, and making stale or missing evidence visible. **Compliance as code** means versioning the inputs, mappings and executable checks that can be evaluated consistently. A CI run can expose evidence gaps, make changes easier to review and help another evaluator reproduce checks. Activities such as training, inquiries and decisions about distribution obligations require records of actual work and accountable review.

## Architecture

Solid boxes and arrows show the implemented workflow. Dashed branches show planned extensions. [GitHub Actions workflow](.github/workflows/ci.yml) · [Design handoff](docs/HANDOFF.md)

```mermaid
flowchart TD
    A["Push, PR, manual or scheduled run"] --> B["Locked Rust build, tests, REUSE and dependency scans"]
    B --> C["Cargo and ELF evidence, SPDX source and build SBOMs"]
    C --> D["SPDX SHACL and inventory consistency checks"]
    B --> E["Technical results and Gemara evaluation log"]
    F["Local checklist mappings and review records"] --> G["Python checklist evaluation and Gemara log"]
    E --> G
    D --> H["CI check result and evidence artifact"]
    E --> H
    G --> H
    G --> I["Readiness report and blocked release decision"]
    D -.-> J["Planned SBOM profile checks and OPA rules"]
    G -.-> K["Planned CDXA and SPDX 3.1 assurance exports"]
    J -.-> L["Planned signed evidence, replay and authorized declaration"]
    K -.-> L
    classDef planned stroke-dasharray: 5 5;
    class J,K,L planned;
```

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

Inspect `output/technical-results.json`, `output/sbom-quality.json` and `output/readiness.json`. GitHub Actions also validates the Gemara catalogs and evaluation logs and uploads `compliance-evidence` on success. It can upload `ci-diagnostics` when a failure produces diagnostic files. RustSec advisory data is refreshed at evaluation time. The schedule evaluates the checked-out revision. [Verified implementation status](docs/IMPLEMENTATION-STATUS.md)

## Gemara and OpenChain

The repository models six technical checks and 69 project-specific checklist entries with Gemara v1.6.0 Control Catalogs and Evaluation Logs. The checklist IDs identify ordinal positions in the 34-item and 35-item OpenChain checklists. A Python evaluator checks recorded answers and supporting evidence, and CUE validates the generated Gemara documents. The original questions are authoritative. The mapping still needs an item-by-item audit, and the program records remain pending. An ordinary CI pass establishes the technical result for that run. [Gemara v1.6.0](https://github.com/gemaraproj/gemara/tree/v1.6.0) · [Checklist sources](compliance/SOURCES.md) · [Review procedure](compliance/PROCEDURES.md)

NIST OSCAL v1.1.3 organizes control information into control, implementation and assessment models, including catalogs, profiles, system security plans and assessment results. Gemara v1.6.0 provides CUE schemas for artifacts such as guidance, controls, policy, evaluation and enforcement. The experiment chose Gemara because its Control Catalog and Evaluation Log match the current trial of mapping OpenChain checklist entries to controls and emitting evidence-linked results from CI. Mapping those results to OSCAL is a possible interoperability study. [NIST OSCAL v1.1.3](https://github.com/usnistgov/OSCAL/tree/v1.1.3) · [Gemara v1.6.0](https://github.com/gemaraproj/gemara/tree/v1.6.0)

## SBOMs and quality assessment

The SPDX 3.0.1 source SBOM records the lock-resolved Cargo graph, including build and development context where present. The build SBOM adds embedded Cargo observations, the executable's SHA-256 and SHA-512, and direct external ELF links. An embedded Cargo entry can overreport bytes linked into the executable. ELF `DT_NEEDED` covers direct links, and GLIBC symbol versions describe ABI requirements. The full static composition and deployed dependency closure remain open. [SPDX 3.0.1](https://spdx.github.io/spdx-spec/v3.0.1/) · [Binary evidence and review](docs/BINARY-RELEASE.md)

Both SBOMs passed official-model SHACL validation and local identity, relationship and evidence checks. Quality assessment against the OpenChain Telco SBOM Guide 1.2 draft, CISA 2026 Minimum Elements and BSI TR-03183-2 v2.1.0 remains `UNKNOWN` for both documents. M3 will pin the exact reference revisions and evaluate applicability, content, consistency and authenticity for each SBOM independently. [Roadmap](docs/ROADMAP.md#m3-sbom-quality-assessment)

## Assurance exchange experiments

The planned **CDXA** exporter targets the declarations model in CycloneDX 1.7. Its fields include targets, assessors, claims, evidence and attestations, with an affirmation where applicable. The planned **SPDX 3.1** experiment will study how an RDF graph can link assurance information to software and existing SBOM elements. The 3.1 RC1 model includes `Specification` and `Requirement`, with `RequirementVerification` in the Functional Safety profile. Whether these terms can express general compliance evidence faithfully is an open question. Both planned exporters derive from the same Gemara evaluation and evidence records. [CycloneDX 1.7 schema](https://github.com/CycloneDX/specification/blob/1.7/schema/bom-1.7.schema.json) · [SPDX 3.1 RC1](https://spdx.github.io/spdx-spec/v3.1-RC1/)

Possible approaches include linking external assurance records to stable SPDX element identifiers and digests, mapping concepts to native SPDX 3.1 terms when their semantics fit, and recording gaps for concepts that need supplementary data. An export should retain enough source references to reconstruct why a claim was mapped. [Research questions](docs/FINDINGS.md)

## Public and non-public policy environments

The project uses public examples and public-safe evidence. An organization could run the same collectors with access-controlled policy and review records, then publish a scoped summary and digests where disclosure is authorized. A recipient with access to the public artifacts could verify integrity and provenance within the disclosed scope if the necessary verification material were provided. Full replay would require access to the relevant restricted inputs. The planned private-policy demonstration uses synthetic material. [Trust boundaries](docs/HANDOFF.md#4-architecture-and-trust-boundaries)

## Roadmap

| Milestone | Current status |
| --- | --- |
| M1 Development and CI Baseline | Implemented and experimentally verified in GitHub Actions |
| M2 Software Supply Chain Evidence | Partially implemented. Build and SBOM evidence verified in CI. Static-input, license-obligation and candidate-archive review remain open |
| M3 SBOM Quality Assessment | Partially implemented. Local consistency checks verified. External profiles are pending |
| M4 Continuous Conformance Assessment | Partially implemented. Catalogs, logs and record checks exist. Substantive assessment and genuine evidence are pending |
| M5 Security and Enforcement | Partially implemented. CI scanning and CRA deadline simulation exist. Release monitoring and enforcement remain open |
| M6 Interoperable Assurance | Planned. CDXA, SPDX 3.1 and synthetic private-policy demonstrations are pending |
| M7 Verifiable Self-Certification | Partially implemented. Digest and archive checks exist. Authorization, signing and independent replay remain open |
| M8 Integrated PoC Release | Partially implemented. Draft workflow exists. The target `v0.1.0-alpha.1` remains blocked |

Each milestone links its verification evidence, acceptance criteria and remaining research questions. [Detailed roadmap](docs/ROADMAP.md) · [Alpha acceptance criteria](docs/ALPHA-COMPLETION.md) · [Experimental findings](docs/FINDINGS.md)

## Feedback and contributions

Feedback is welcome on evidence gaps, SBOM validation, reproducibility and mappings between models. For public issues, include the commit or CI run and steps to reproduce. Follow the DCO and REUSE requirements when contributing. Use the private reporting process for vulnerabilities. [Issues](https://github.com/TakashiNinjouji/selfcert-example/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Licensed under [Apache-2.0](LICENSE). Copyright 2026 selfcert-example contributors.
