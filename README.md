# selfcert-example

A personal open source proof of concept by Takashi Ninjouji demonstrating evidence-driven preparation for OpenChain ISO/IEC 5230:2020 and ISO/IEC 18974:2023 self-certification. Not an employer project, certification service, or actual declaration of conformance.

[![CI](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml/badge.svg)](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml)

## Run
On x86-64 Linux, install rustup, Python 3.12.14, Go 1.26.11, Git, curl,
binutils, a C toolchain and jq. CI uses Ubuntu 24.04. Run from the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
bash scripts/bootstrap-ci.sh
python -m unittest discover -s tests -v
python scripts/run_checks.py
python scripts/assess_checklist.py
jq -e '.technicalResult == "Passed"' output/readiness.json
```

The bootstrap uses `rust-toolchain.toml`, `Cargo.lock` and
`requirements-dev.txt`. Update pins in a reviewed change and rerun CI.
RustSec advisory data is refreshed at evaluation time. GitHub Actions also
validates the Gemara catalogs and evaluation logs. Download
`compliance-evidence` on success or `ci-diagnostics` when a failed step produced
diagnostics. Enable GitHub Issues and private vulnerability reporting. Program
conformance requires the applicable operational evidence and maintainer review.

## Program
Read [POLICY.md](POLICY.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [training records](compliance/TRAINING.md), [threat review](compliance/THREATS.md), [official references](compliance/SOURCES.md) and [declaration status](compliance/DECLARATION.md). The checklist JSON uses ordinal positions in the two 2025-08-18 checklists, not ISO clause numbers. All manual items start pending; technical evidence is mapped separately. Review each item against the official text and append dated evidence and maintainer decisions. Record actual awareness, resources, competence, inquiries, vulnerability actions and release obligations. Do not publish a real declaration until all requirements are met. Scope includes source and x86-64 GNU binary distribution. CI artifacts expire: archive approved records separately.

## Limits
Cargo metadata includes resolved development/build and platform dependencies, not an exact binary inventory. License checks are a conservative automated gate, not legal advice. Audit database evolves; keep scan results and record database revision when operationalizing. Gemara technical catalog and log target v1.6.0; schema validation is performed in CI, not yet verified by the authoring environment. No CDXA or SPDX 3.1 assurance export in this initial version. Actions tags and tool versions require further supply-chain pinning. A digest manifest is not a signature. No official certification submission is automated.

License: Apache-2.0. Copyright 2026 selfcert-example contributors.

## Full checklist coverage (v0.1.0-alpha.1 development snapshot)

The 34 ISO/IEC 5230 and 35 ISO/IEC 18974 checklist ordinals are mapped to individual project-specific assessment instructions, candidate evidence and Gemara controls. See `compliance/checklist.json`, `compliance/gemara-checklist-controls.json` and `compliance/PROCEDURES.md`. The original OpenChain questions remain authoritative (see SOURCES.md). The technical controls are separate supporting checks, not proof of conformance.

Populate the actual operational records under `compliance/records/`; empty templates are not evidence of implementation. For each item, review all candidate evidence and record `answer` (`yes`, `no`, or `pending`), `reviewer` (`TakashiNinjouji`), `reviewedAt` (ISO date), `rationale`, and `evidence` (array of repository-relative `path` and SHA-256 `sha256` pairs). Archive actual release evidence durably before review; do not reference ephemeral output files. Re-review changed evidence and at least annually. Do not enter a positive answer unless the corresponding original question is actually satisfied. Record dated standard-specific reviews and explicit affirmations in conformance.json. The checker tests record structure and digests, not the truth of human judgments or legal sufficiency. Reviewer strings are not authenticated signatures. Use a trusted review and commit process.

CI produces `gemara-checklist-evaluation.json` and `readiness.json` in addition to the technical results. Missing, stale or changed evidence blocks a positive result. Even READY_FOR_FINAL_REVIEW does not publish an actual declaration. Ordinary CI remains a technical gate and may succeed while the program is NOT_READY. Full Alpha roadmap features (CDXA, SPDX 3.1, signed declarations, independent verification, private-mode demonstration) remain separate work; this snapshot does not represent their completion.

## GNU binary distribution (development snapshot)
The sole binary target is `x86_64-unknown-linux-gnu`. The CI generates `sbom-source.spdx.json` and `sbom-binary.spdx.json`, records embedded Rust dependency and ELF information, and collects original license material. A separate human distribution review is required before binary packaging. The manual draft-release option signs and verifies a reviewed candidate but does not publish it or assert conformance. See [binary release procedure](docs/BINARY-RELEASE.md) and [updated Alpha acceptance criteria](docs/ALPHA-COMPLETION.md). The actual native/static component review, full CDXA/SPDX 3.1 assurance pipeline, and real conformance are not complete.

## Automation development snapshot
The maintainer selected automatic declarations and manual release approval. See `policies/automation.json` and `compliance/records/maintainer-bootstrap.json`. The latter records six first-party confirmations from the maintainer; it does not automatically approve any checklist items. The new local consistency checks and SHA-512 complement SPDX SHACL. Telco 1.2 draft, CISA 2026 and BSI 2.1.0 full checks are explicitly UNKNOWN until implemented and verified. `output/decision.json` blocks packaging and declaration; do not bypass it. The six-hour schedule presently evaluates the checked-out revision, not the published latest release. The CRA module is a deadline simulation only. Run `python -m unittest discover -s tests -v` for offline fixture tests. See `docs/IMPLEMENTATION-STATUS.md`.
