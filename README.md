# selfcert-example

A personal open source experiment in Continuous Compliance and Compliance as Code.  
This proof of concept explores how activities supporting self-certification against ISO/IEC 5230:2020 and ISO/IEC 18974:2023 might be integrated into CI/CD pipelines. The primary objective is to investigate the feasibility of such workflows rather than to provide a comprehensive or production-ready compliance solution. 

The policies and artifacts are intended solely to explore workflow feasibility, not to demonstrate operational suitability or quality. This project makes no claim of conformance or regulatory compliance. CRA-inspired workflows illustrate possible implementation approaches. 

To try the approach in your own project, use the language-independent [kit](https://github.com/TakashiNinjouji/selfcert-kit). It adds a policy, procedures and records to a project without changing its code or build, and evaluates all 69 checklist items into a Gemara Evaluation Log in three steps.

This repository is one of three:

| Repository | Role |
| --- | --- |
| [selfcert-kit](https://github.com/TakashiNinjouji/selfcert-kit) | Checklist catalogs, evaluator, templates and the reusable workflow. Included here as the `kit/` submodule; clone with `--recurse-submodules`. |
| [selfcert-pvtr](https://github.com/TakashiNinjouji/selfcert-pvtr) | Privateer plugin that evaluates from the Gemara Policy and review logs. CI here compares its results with the kit's. |
| selfcert-example | This Rust sample project, which uses the kit and keeps its own records and technical checks. |

[![CI](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml)

## Current results

On 2026-12-03 the evaluation of `main` reported 67 of the 69 checklist items `Passed`: 33 of 34 for ISO/IEC 5230 and 34 of 35 for ISO/IEC 18974. The two remaining items are the completeness affirmations. They stay `Needs Review` because the maintainer has not affirmed conformance, and the decision remains `NOT_DECLARED`. Each evaluation of `main` is signed, and its records are kept on the [`evidence` branch](https://github.com/TakashiNinjouji/selfcert-example/tree/evidence). A `Passed` item means that the recorded review and the linked checks meet the evaluator's rules. It does not establish conformance. [Signed run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47012383073) · [Verify the evidence](docs/VERIFY-EVIDENCE.md) · [Figures and sources](docs/IMPLEMENTATION-STATUS.md#current-figures)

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
| Sample application | Rust CLI that serves as the subject of evidence collection | [src/](src/), [Cargo.lock](Cargo.lock) |
| Policy (hypothetical) | Policy text and machine-readable parameters for the experiment | [POLICY.md](POLICY.md), [policies/automation.json](policies/automation.json) |
| Reusable kit | Gemara guidance and control catalogs, evaluator, templates, `init` and a reusable workflow that other projects can reuse | [kit/](https://github.com/TakashiNinjouji/selfcert-kit), [selfcert.yml](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/.github/workflows/selfcert.yml) |
| Checklist mapping | Project evidence and technical checks for each of the 69 kit entries | [compliance/checklist.json](compliance/checklist.json), [selfcert.json](selfcert.json) |
| Gemara Control Catalogs | Six technical controls and 69 checklist controls | [compliance/gemara-controls.json](compliance/gemara-controls.json), [kit/controls/](https://github.com/TakashiNinjouji/selfcert-kit/tree/main/controls) |
| Gemara reference exports | Guidance Catalog, Policy and Enforcement Log | [kit/guidance/](https://github.com/TakashiNinjouji/selfcert-kit/tree/main/guidance), [kit/export/gemara.py](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/gemara.py) |
| Gemara SBOM quality and threats | SBOM quality controls and log, capabilities and threats from the threat review | [scripts/gemara_sbom.py](scripts/gemara_sbom.py), [scripts/gemara_threats.py](scripts/gemara_threats.py) |
| Review records | Maintainer answers, rationale and digests of reviewed evidence | [compliance/records/](compliance/records/) |
| Technical checks | Build, REUSE, license, advisory, SBOM and binary checks | [scripts/run_checks.py](scripts/run_checks.py) |
| SBOM generation | SPDX 3.0.1 source and build SBOMs, SHACL validation | [scripts/export.py](scripts/export.py), [scripts/binary.py](scripts/binary.py), [scripts/validate.py](scripts/validate.py) |
| SBOM consistency | Comparison of SBOM claims with build evidence | [scripts/sbom_quality.py](scripts/sbom_quality.py) |
| Checklist evaluation | Evaluation of review records and technical results per entry | [scripts/assess_checklist.py](scripts/assess_checklist.py) |
| Decision | Fail-closed readiness, declaration and release status | [scripts/decision.py](scripts/decision.py) |
| Supply and monitoring records | Append-only record of each supply event and monitoring run, read by the `supply` and `monitor` checks | [scripts/supply_records.py](scripts/supply_records.py), [`evidence` branch](https://github.com/TakashiNinjouji/selfcert-example/tree/evidence) |
| CDXA export | CycloneDX 1.7 attestations for all 69 items, validated against the pinned schema | [kit/export/cdxa.py](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/cdxa.py) |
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

Inspect `output/technical-results.json`, `output/sbom-quality.json` and `output/readiness.json`. GitHub Actions also validates the Gemara catalogs and evaluation logs and uploads `compliance-evidence` on success. It can upload `ci-diagnostics` when a failure produces diagnostic files. RustSec advisory data is refreshed at evaluation time. The schedule evaluates the checked-out revision. When the schedule does not run, the maintainer can start the same monitoring by hand on `main`. [Verified implementation status](docs/IMPLEMENTATION-STATUS.md)
## Applying Gemara to OpenChain self-certification

### How Gemara is used

Each official checklist question corresponds to one local entry, and each entry becomes a control in a Gemara v1.6.0 Control Catalog with one assessment requirement. The six technical checks form a separate catalog. On every run, CI writes Gemara Evaluation Logs for both catalogs, and CUE validates them against the pinned Gemara schemas. The kit also generates a Guidance Catalog (L1) for the 69 questions and, on every run, the project's Policy (L3) and an Enforcement Log (L6) for the release and declaration gates. These three schemas are experimental in v1.6.0, so the documents are reference exports that the evaluation does not read. [Gemara exports](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/README.md#gemara-exports) The sample project adds three uses of stable schemas: a Control Catalog and Evaluation Log for the selected SBOM quality rules, and Capability and Threat Catalogs generated from the [threat review](compliance/THREATS.md), linked from the technical controls. The verifier can write its result as an Audit Log (L7), an experimental schema. [Verification](docs/VERIFY-EVIDENCE.md) The local IDs, such as `OC-5230-21`, give ordinal positions in the 34-item and 35-item checklists. They are not clause numbers. The original questions remain authoritative. [Gemara v1.6.0](https://github.com/gemaraproj/gemara/tree/v1.6.0) · [Checklist sources](compliance/SOURCES.md) · [Review procedure](compliance/PROCEDURES.md)

The diagram traces one entry that combines technical checks with a human review.

```mermaid
flowchart LR
    subgraph entry["Checklist entry"]
        direction TB
        Q["OpenChain ISO/IEC 5230<br/>question 21"]
        E["OC-5230-21 · Component records<br/>method: hybrid"]
        C["Gemara checklist control<br/>requirement OC-5230-21-01"]
        Q --> E --> C
    end
    subgraph inputs["Inputs"]
        direction TB
        TC["Technical checks in CI<br/>sbom, binary, supply"]
        RV["Maintainer review record<br/>answer, reviewer, rationale, date"]
        EV["Reviewed evidence with SHA-256<br/>PROCEDURES.md, binary-review.json<br/>if distributed"]
        TC ~~~ RV --> EV
    end
    subgraph result["Result"]
        direction TB
        R["Evaluation result<br/>Passed, Failed, Needs Review or Unknown"]
        LOG["Gemara L5 entry<br/>and readiness.json issues"]
        R --> LOG
    end
    C --> TC & RV
    TC & RV & EV --> R
```

An entry is `Failed` when the review answer is `no` or a linked technical check fails. It is `Passed` only when the answer is `yes`, the review is at most one year old, and every required evidence file was reviewed with a matching digest. A missing technical result gives `Unknown`. Every other case, such as a pending, stale or outdated review, gives `Needs Review`. The values and their order of severity are those of the Gemara Evaluation Log.

### Potential benefits

- The layers separate what is required (L1 to L3), what was done (L4), what was concluded (L5) and how the conclusion is acted on (L6). This makes it easier to see where a gap lies.
- Schema validation detects malformed records in the same pipeline that produces them.
- Technical and human-reviewed results share one record format while keeping their sources distinct.
- A single evaluation record can serve as the common input for later assurance exports.

### Current challenges

- The 69 entries paraphrase the official questions and still need an item-by-item audit against the authoritative text.
- The checklist questions come from the Gemara Guidance Catalog (L1), the evaluator reads the Control Catalogs (L2) generated from it, and the decision reads the Evaluation Log (L5). The guidance schema is experimental in v1.6.0. Policy and enforcement stay in local formats and are exported to the experimental Gemara schemas for reference. The export found gaps between those schemas and this use. [Feedback drafts](docs/GEMARA-FEEDBACK.md) Audit (L7) covers signing the evaluation of `main` and an Audit Log of each verification, and an audit by someone other than the maintainer and the project CI has not taken place.
- Schema validation checks structure, not substance. The checklist evaluator checks the presence, age and digests of review records, not whether the underlying activity is adequate. Substantive rules, applicability conditions and freshness rules are still pending.
- 54 of the 69 entries currently rely on manual review alone, and the remaining 15 combine review with technical checks. Where the boundary of automation should lie remains an open question.

## Current status

### What works

- A locked x86-64 GNU build and a CI job that keeps failure diagnostics. [M1 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46753670909)
- SPDX 3.0.1 source and build SBOMs that pass official-model SHACL validation and consistency checks against Cargo and ELF evidence. [M2 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360)
- Gemara catalogs and evaluation logs that pass CUE validation, plus review-record checks for age and digests
- A reusable kit that evaluates any project's maintainer reviews into a Gemara Evaluation Log, with templates and an `init` script. [Kit](https://github.com/TakashiNinjouji/selfcert-kit)
- Maintainer reviews for 67 of the 69 items, each bound to the digests of the reviewed files, with the merge gate and the supply records in operation
- Append-only supply and monitoring records on the `evidence` branch, and a signed evaluation of every push to `main`. [Signed run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46967205980)
- A CycloneDX 1.7 attestation export of all 69 items, validated against the pinned schema
- Reference exports of the guidance (L1), the policy (L3) and the gates (L6) to Gemara v1.6.0, validated against the pinned experimental schemas
- SBOM quality results, the threat review and each verification as Gemara documents, validated in CI. [Main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47012383073)
- A fail-closed decision report, a local digest manifest and an archive verifier tested with synthetic fixtures
- A CRA-inspired deadline calculation that runs on synthetic events only

### What remains open

- Assessment against the published OpenChain Telco SBOM Guide 1.2, the CISA 2026 Minimum Elements and BSI TR-03183-2 v2.1.0. All three results remain `UNKNOWN`. [Profile verification plan](docs/M3-PROFILE-BASELINES.md)
- The mapping audit, substantive rules and the two completeness affirmations
- A reliable six-hour schedule. GitHub started the first scheduled run on 2026-12-02 at 21:41 UTC, more than a day after the schedule was added. Manual monitoring runs on `main` remain the fallback. [First scheduled run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46976967754) · [Findings](docs/FINDINGS.md)
- Monitoring of released revisions, exception tracking and corrective-action evidence
- The SPDX 3.1 exporter and a synthetic private-policy scenario
- Authenticated authorization, independent verification outside CI and a reviewed release candidate

### Possible next steps

Work proceeds in milestone order toward `v0.1.0-poc.1`. The package and
`VERSION` use the SemVer prerelease `0.1.0-poc.1`. Git release tags add
the `v` prefix. Candidate approaches include:

- pinning the exact revisions of the SBOM guidelines
- expressing substantive checklist rules in OPA/Rego
- deriving both assurance exports from the same Gemara evaluation record
- binding evidence with in-toto attestations so that a third party can replay the checks

### Milestones

| ID | Milestone | Experimental objective | Status |
| --- | --- | --- | --- |
| M1 | Development and CI baseline | Establish a repeatable build and CI workflow that preserves diagnostics | Implemented and verified in CI |
| M2 | Software supply chain evidence | Generate source and build SBOMs and bind them to the distributed bytes | Partially implemented |
| M3 | SBOM quality assessment | Evaluate SBOMs against SPDX and selected guidelines from OpenChain Telco, CISA and BSI | Partially implemented |
| M4 | Continuous conformance assessment | Explore how Gemara and policy as code can support assessment against both standards | Partially implemented |
| M5 | Security and enforcement | Explore vulnerability monitoring, enforcement, corrective actions and CRA-inspired workflows | Partially implemented |
| M6 | Interoperable assurance | Investigate exchange of assessment information with CDXA and SPDX 3.1 | Partially implemented |
| M7 | Verifiable self-certification | Explore declaration generation, attestation and independent verification | Partially implemented |
| M8 | Integrated PoC release | Integrate the workflows into a reproducible reference example | Partially implemented |

The status reflects the progress of the experiment. It does not indicate conformance with a standard or readiness for operational use. A milestone may record limitations or unresolved questions even when its workflow ran successfully. [Detailed roadmap](docs/ROADMAP.md) · [PoC acceptance criteria](docs/ALPHA-COMPLETION.md) · [Implementation status](docs/IMPLEMENTATION-STATUS.md)

## Reference notes

These notes record the reasoning behind design choices in this experiment. They are not general evaluations of the specifications.

### Gemara and OSCAL

| Aspect | Gemara v1.6.0 | NIST OSCAL v1.2.3 |
| --- | --- | --- |
| Scope | Layered model from guidance to audit: guidance, control, threat and risk catalogs, policy, evaluation, enforcement and audit logs, and mapping documents | Catalog, profile, component definition, system security plan, assessment plan, assessment results, plan of action and milestones, and control mapping, which v1.2.0 added |
| Format | CUE schemas that validate JSON or YAML data | Models defined in Metaschema and published as XML and JSON schemas, with YAML support |
| Maturity | Recent and still evolving. Each schema has a lifecycle status. In v1.6.0 the Control Catalog, Threat Catalog and Evaluation Log are stable, and the Guidance Catalog, Policy, Enforcement Log, Audit Log and Mapping Document are experimental | Established, with a broad ecosystem of tools and adopters. v1.2.3 is a patch release from August 2026 that mainly updates dependencies |
| Fit for the current trial | Control Catalogs and Evaluation Logs correspond directly to checklist entries and per-run CI results, and both are stable schemas | Assessment results could represent per-run results, and control mappings could relate checklist entries to other catalogs. The mapping is not yet studied |

The experiment uses Gemara because its Control Catalog and Evaluation Log closely match the current scope, and CUE validation fits easily into CI. Gemara v1.6.0 also defines Guidance Catalog, Policy and Enforcement Log schemas, but they are experimental, so the trial keeps L1, L3 and L6 in local formats and exports them to those schemas for reference only. This choice does not imply that one specification is preferable to the other. Possible correspondences for an interoperability study are the Gemara Control Catalog and the OSCAL catalog, the Evaluation Log and assessment results, and the Mapping Document and control mapping. [Gemara v1.6.0](https://github.com/gemaraproj/gemara/tree/v1.6.0) · [NIST OSCAL v1.2.3](https://github.com/usnistgov/OSCAL/tree/v1.2.3) · [OSCAL v1.2.3 model reference](https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/)

### CDXA and SPDX 3.1

| Aspect | CDXA in CycloneDX 1.7 | SPDX 3.1 RC1 |
| --- | --- | --- |
| Status | Published specification | Release candidate |
| Relevant concepts | Declarations with targets, assessors, claims, evidence and attestations, and an affirmation where applicable | `Specification` and `Requirement`, with `RequirementVerification` in the Functional Safety profile |
| Potential strength | Designed for statements of conformance to standards | Can link assurance information to software and SBOM elements in one RDF graph |
| Open question | How to represent the scope and provenance of mixed technical and human evidence | Whether terms from a safety context can express general compliance evidence faithfully |
| Role in this project | Unsigned exchange exporter for all 69 items | Planned experimental exporter |

The two formats need not be mutually exclusive. Both exporters derive from the same Gemara evaluation and evidence records and do not make conformance decisions of their own, so that information lost in each mapping can be compared on the same data. [CycloneDX 1.7 schema](https://github.com/CycloneDX/specification/blob/1.7/schema/bom-1.7.schema.json) · [SPDX 3.1 RC1](https://spdx.github.io/spdx-spec/v3.1-RC1/)

To make further use of SPDX 3, the following approaches could be considered:

- link external assurance records to stable SPDX element identifiers and digests
- map concepts to native SPDX 3.1 terms where the semantics fit
- record gaps for concepts that need supplementary data, as input for discussion with the SPDX community

In each case, an export should keep enough source references to reconstruct why a claim was mapped. [Research questions](docs/FINDINGS.md)

### Public and non-public policies in organizations

This project uses public examples and public-safe evidence only. In an organization, some policies, procedures and review records are likely to be confidential. One possible approach is outlined below.

- Keep the controls and the public policy summary in the open, and refer to internal documents by identifier and digest.
- Run the same collectors and evaluators in an access-controlled environment.
- Publish a scoped summary, digests and signed attestations where disclosure is authorized.

A recipient could then verify integrity and provenance within the disclosed scope, but full replay would still require access to the restricted inputs. The planned demonstration uses synthetic material only. [Trust boundaries](docs/HANDOFF.md#4-architecture-and-trust-boundaries)

## Feedback and contributions

Feedback is welcome on the information models, assessment methods, automation boundaries, interoperability and the limitations identified so far. For public issues, include the commit or CI run and the steps to reproduce. Follow the DCO and REUSE requirements when contributing, and use the private reporting process for vulnerabilities. [Issues](https://github.com/TakashiNinjouji/selfcert-example/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Licensed under [Apache-2.0](LICENSE). Copyright 2026 selfcert-example contributors. The kit in `kit/` is the [selfcert-kit](https://github.com/TakashiNinjouji/selfcert-kit) submodule, licensed under Apache-2.0 with its templates and examples dedicated to the public domain under CC0-1.0; see its README.
