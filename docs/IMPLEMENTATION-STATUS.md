# Alpha implementation status — 2026-12-02

This snapshot is incomplete and deliberately fail-closed. No declaration, publication or actual conformance is claimed. The agreed scope is source and x86-64 GNU binary, single maintainer, automatic declaration with separate manual publication approval. F01–F06 are recorded as first-party assertions only; all per-item reviews remain pending. The crate allowlist is provisional (Apache-2.0, MIT), not a comprehensive compatibility determination. Native/static and dynamic dependency review remains mandatory.

| ID | Acceptance criterion | Status |
|---|---|---|
| A14 | 69 substantive deterministic rules | Existing review-record checker only; incomplete |
| A15 | Gemara effective requirements | Pending |
| A16 | GitHub API evidence | Pending |
| A17 | OPA evaluation | Pending; Python provisional gate |
| A18 | License obligations as code | Existing inventory/review gate; partial |
| A19 | Evidence expiry/invalidation | Existing digest/age checks; partial |
| A20 | Enforcement records | Blocker report only; partial |
| A21 | Exception issues | Pending |
| A22 | Release | Superseded: manual publication approval; candidate path blocked |
| A23 | Signed continuous status | Pending |
| A24 | Declaration delegation | Intent recorded; authentication pending |
| A25 | Declaration lifecycle | Pending |
| A26 | External replay | Partial local checks |
| A27 | End-to-end cases | Offline fixtures only |
| A28 | Telco 1.2 draft | UNKNOWN; full mapping and validator pending |
| A29 | CISA 2026 | UNKNOWN; full mapping and validator pending |
| A30 | BSI 2.1.0 | UNKNOWN; full mapping and validator pending |
| A31 | Separate source/binary guideline evaluation | Report structure only |
| A32 | SHA-256 and SHA-512 | Both executable digests generated and verified; candidate verifier tested with synthetic archives |
| A33 | Delivery scope and dependency consistency | Cargo package identities and edges, embedded observations, and external ELF links checked; static completeness unresolved |
| A34 | SBOM signature | Existing candidate attestation workflow only; untested |
| A35 | Gemara quality integration | Pending |
| A36 | SBOM quality gate | Python fail-closed placeholder; OPA pending |
| A37 | External guideline replay | Pending |

CRA-inspired policy: six-hour monitoring schedule, severity-specific triage/remediation targets, Article 14 deadline calculator (24h/72h/14d or one calendar month). The calculator accepts simulated events only; no actual reports. Monitoring published release and real vulnerability tracking remain pending. Reference: https://eur-lex.europa.eu/eli/reg/2024/2847/oj

External validation targets: https://github.com/OpenChain-Project/Telco-WG/blob/main/OpenChain-Telco-SBOM-Guide_1.2_DRAFT_EN.md ; https://www.cyber.gov.au/publication/2026-minimum-elements-for-a-software-bill-of-materials-sbom ; https://github.com/spdx/ntia-conformance-checker . Pin revisions before claiming conformance. The local checks do not substitute for these profiles.

## M1 development and CI baseline

The checked-out initial revision `16940cf` already contains Cargo.lock and
pins Rust 1.100.1 for x86-64 GNU. The current patch retains both and adds
version-pinned Python development dependencies and a shared CI bootstrap.
The source and build SBOM exporters share the corrected SPDX 3.0.1 creator
and license expression fields.

[GitHub Actions run 46730377397](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46730377397)
failed in Gemara validation and skipped the existing evidence upload.
Locally, CUE 0.14.2 rejected the v0.15.1 language version used by Gemara v1.6.0.
The updated workflow pins CUE 0.15.1 and uploads diagnostic logs separately
on failure. [Main run 46753670909](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46753670909)
passed after M1 merged and uploaded the compliance evidence. The failure
diagnostics step was skipped in that successful run.

Local verification on x86-64 Linux with Rust 1.100.1, Python 3.12.14 and Go
1.26.11 passed the locked target build, executable smoke test, 15 Python
tests, REUSE lint and all six technical checks. Cargo's test command
completed with zero Rust unit tests. Both SPDX SBOMs passed SHACL validation,
both Gemara catalogs and evaluation logs passed CUE validation, and the
evidence manifest verified. The program checklist still has 69 pending
items and the policy decision remains blocked.

## M2 build and SBOM evidence

The source SBOM covers the lock-resolved Cargo graph. The build SBOM retains
target-resolved context and identifies observations from the executable's
embedded Cargo inventory. Checks compare package identities and edges, match
the resolution to Cargo.lock, and compare the executable's ELF and embedded
observations to the recorded evidence. The executable is the distribution
artifact. Its direct ELF dependencies are external links with unknown
installed versions. The Rust compiler identity is recorded alongside the
standard library toolchain input.

Local x86-64 GNU validation passed the six technical checks, both official
SPDX 3.0.1 SHACL validations, and both SBOM consistency checks. The Python
suite exercises missing Cargo packages and edges, changed external link scope
and executable tampering, including a mismatched SHA-512 in a synthetic
candidate archive.

Native/static linker input completeness and actual third-party distribution
obligations remain open. A reviewed distribution archive requires the
maintainer's real component review; candidate verification used fixtures.
