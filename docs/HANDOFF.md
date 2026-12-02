<!-- SPDX-FileCopyrightText: 2026 selfcert-example contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
# selfcert-example — Engineering handoff and implementation specification

**Design baseline:** 2026-12-01 (JST) • **Target release:** `v0.1.0-poc.1`

This document records the agreed design and maintainer decisions. Section 3 preserves the original archive baseline. Repository-facing documentation, code, comments and issue titles should normally be in English. Communication with the maintainer may be in Japanese. [Implementation status](IMPLEMENTATION-STATUS.md) · [Roadmap](ROADMAP.md)

## 1. Mission and non-goals

Build an openly reusable, small, evidence-driven reference implementation of **Continuous Self-Certification as Code** for an independent open source project seeking self-certified conformance with ISO/IEC 5230:2020 and ISO/IEC 18974:2023 (OpenChain). Demonstrate automated collection, assessment, enforcement, signed declaration and third-party replay in GitHub Actions. Prefer a bounded best-case example with real evidence over generic enterprise functionality. Include negative and recovery scenarios. Do not confuse an illustrative test with actual conformance.

The application is deliberately trivial; the compliance pipeline is the research contribution. Use no paid infrastructure, persistent database, Kubernetes, AI/LLM in the assessment path, Lean, or generic license compatibility solver. Do not expand platforms. Keep Rust-specific collectors separate from generic SBOM quality, governance, exporter and verification modules so other projects (e.g. Yocto or AOSP) can reuse them.

## 2. Identity, scope and decisions (confirmed)

| Attribute | Value |
|---|---|
| Project | `selfcert-example` |
| Intended public repository | `https://github.com/TakashiNinjouji/selfcert-example` (existence/permissions not verified) |
| Maintainer | Takashi Ninjouji; GitHub `TakashiNinjouji` |
| Maintainer's Git email | `5800633+TakashiNinjouji@users.noreply.github.com` |
| Copyright | `2026 selfcert-example contributors` (preserve third-party notices; do not overwrite original rights) |
| License | Apache-2.0; REUSE, SPDX headers and REUSE.toml |
| Contribution | DCO 1.1, no CLA, Upstream First |
| App | Rust edition 2024, `serde_json = "1"`, prints `{"message":"Hello, world!"}` |
| Distribution scope | Source AND binary, including program governance, development, maintenance, CI and release operations |
| Only binary target | `x86_64-unknown-linux-gnu`, Ubuntu 24.04 runner |
| Version | `0.1.0-poc.1` in Cargo.toml/VERSION; Git tag `v0.1.0-poc.1` only when ready |
| Governance | One maintainer may hold all roles; annual review; records retained >=3 years |
| Support | Latest release only; explicitly communicate end of support; no claim of CRA support-period compliance |
| Formal declaration | Fully automatic under authenticated standing delegation (D06); no per-declaration manual gate |
| Release publication | Manual approval each release (D07), after automated assessment and candidate validation |
| CDXA / SPDX 3.1 | Independent exporters; CDXA exchange, SPDX 3.1 experimental; not inputs to ISO conformance judgment |
| Public/private | Actual policy and public-safe evidence open; synthetic private-policy example only; never expose confidential vulnerabilities, legal advice, credentials |

D02: licenses compatible with Apache-2.0 for the actual usage/linking/distribution; restrict approved set to real dependencies of this PoC. Initial provisional crate allowlist Apache-2.0 and MIT; consider Unicode-3.0 only if resolved dependencies require it and approved. No broad blanket compatibility claim. Native/toolchain review separate. D04: CRA-inspired security objectives and report simulation (section 7). D01, D03, D05, D08 as table above. These decisions were supplied by the maintainer in the design consultation, not independently authenticated Git records. A maintainer-authenticated commit/approval must bind the actual policy and delegation before real declarations can be emitted. Do not impersonate the maintainer or fabricate a DCO sign-off; agent commits should use authorized actual contributor identity. A maintainer may sign off their own commits after reviewing them.

The [Version 1.0 policy draft](../POLICY.md#POL-SCOPE) captures the
maintainer's updated scope decision: each merge to `main` is a source
supply event, and support covers both the current `main` head and the
latest published release. The table above preserves the earlier
latest-release-only design. Adoption is recorded separately.

### 2.1 Persistent first-party human evidence (confirmed 2026-12-01)

F01 responsibility for OSS license/security management; F02 ability to secure time, tools and funds; F03 self-assessed competence based on training/experience; F04 awareness of policy, objectives, roles and consequences; F05 access to legal expertise via legal consultation services of the bar association serving the maintainer's place of residence; F06 ability to assess security or obtain appropriate expert assistance. All six explicitly confirmed by maintainer. Next review target 2027-12-01; invalidate sooner on relevant role, competence, scope, policy or resource changes. Do not infer that an actual legal consultation occurred or that all 69 requirements are satisfied. Record role-specific competence and evidence; verify public badges as feasible. Preserve provenance of supplied assertions and bind them to adopted scope/policy; request only genuine missing factual confirmation.

Public training links supplied:
- LFD121: https://www.credly.com/badges/60bd291c-2084-410f-98d7-690bb819f8e7/public_url
- LFC191: https://www.credly.com/badges/f7be07f7-c21b-400c-9995-5db177eed2f9/public_url
- LFC193: https://www.credly.com/badges/33b55eee-b217-4937-bdba-4e3242e983e3/public_url
- LFC194: https://www.credly.com/badges/54bc4fbc-16f4-401d-90dd-70976228823c/public_url

## 3. Historical archive baseline

Use **selfcert-example-alpha1-automation.zip** as the only initial code baseline if the GitHub repository has not already superseded it. SHA-256 at handoff: `c5f84a831061e983eaa0dd13a7a89cc6e320d17b10af35418ed8090b6151bfac`. Archive root `selfcert-example/`. Do not overwrite existing repository changes blindly. Inspect remote, branch and diff first.

The following inventory describes the original handoff archive. The GitHub repository has since superseded it. [Current implementation status](IMPLEMENTATION-STATUS.md)

| Path | Responsibility / current limitation |
|---|---|
| `Cargo.toml`, `src/main.rs`, `VERSION` | Minimal app; **Cargo.lock absent** |
| `POLICY.md`, `CONTRIBUTING.md`, `SECURITY.md`, `REUSE.toml`, `LICENSES/` | Draft/adoptable policies, DCO, REUSE; real lint not verified |
| `compliance/checklist.json` | 69 local checklist IDs and assessment instructions; paraphrases, mapping must be re-audited against official text |
| `compliance/gemara-controls.json`, `gemara-checklist-controls.json`, `control-mapping.json` | Six technical controls and 69 checklist controls, CUE compliance unverified |
| `compliance/records/` | Bootstrap assertions and pending assessments, participants, releases, operations, vulnerabilities, binary review, conformance |
| `compliance/TRAINING.md`, `THREATS.md`, `PROCEDURES.md`, `DECLARATION.md`, `SOURCES.md` | Supporting documents |
| `policies/automation.json` | Confirmed intent, not authenticated authorization |
| `scripts/export.py`, `validate.py` | Source SPDX exporter and SHACL validation |
| `scripts/binary.py`, `distribution.py`, `verify_release.py` | GNU ELF/build SBOM, third-party evidence collection, review-gated package, local archive verifier |
| `scripts/run_checks.py` | Six technical checks and Gemara technical log |
| `scripts/assess_checklist.py` | Review-record based evaluator; not yet 69 substantive automated rules |
| `scripts/sbom_quality.py` | Local consistency checks, external profiles hard-coded UNKNOWN; qualityGate NOT_READY |
| `scripts/decision.py` | Intentionally hard-coded BLOCKED/NOT_DECLARED with outstanding authorization, exporter and verifier blockers |
| `scripts/cra.py`, `examples/cra-events.json` | Deadline calculator and synthetic events only |
| `scripts/manifest.py` | Local digest manifest; review scope and coverage |
| `.github/workflows/ci.yml` | push/PR/manual/6-hour schedule; evaluates and has candidate draft job; not tested on GitHub; tag trigger absent |
| `tests/` | 15 fixture-based unittest tests |
| `docs/ALPHA-COMPLETION.md`, `docs/IMPLEMENTATION-STATUS.md`, `docs/BINARY-RELEASE.md` | A01–A37 criteria/status and binary procedure |

**Verified in this handoff:** `python -m unittest discover -s tests -v` ran 15 tests, all passed (fixture tests). No real Rust build, REUSE lint, official SHACL, Gemara CUE, OPA, external validators, GitHub runs, actual signed artifacts, or real conformance demonstrated. No GitHub repository modification in this handoff. Previous draft docs may conflict with later decisions; reconcile them.

Important technical debt discovered in current workflow: floating Rust stable and unpinned Actions/cargo-deny/cargo-audit; `if: success()` on upload may discard failure diagnostics; technical result alone determines final ordinary CI exit; `decision.py` cannot reach READY; only default-branch monitoring, not released commit; draft job currently requires manual environment but also signs candidates, contrary to desired separate declaration/publication stages. Install commands and schema paths must be validated, not assumed. `run_checks.py` couples cargo-audit nonzero finding with generic failure; distinguish findings from tool errors and program conformance. `sbom_quality.py` compares name/version subset, not complete package identity or edge coverage; strengthen. No automatic publication until gates actually implemented. Do not remove hard blockers without replacing them with substantive checks and negative tests.

## 4. Architecture and trust boundaries

```
Normative guidance + versioned checklist mappings
    -> Gemara controls + adopted policy + effective requirements
    -> evidence collectors (Cargo, ELF, REUSE, advisories, GitHub API, human records)
    -> normalized assessment input + explicit as-of timestamp
    -> deterministic OPA/Rego evaluation / evidence validation
    -> canonical assessment record (Gemara Evaluation Log + linked review records)
    -> enforcement and current status
    -> independent CDXA and experimental SPDX 3.1 exporters + gap report
    -> evidence manifest + signed in-toto attestations + third-party replay
    -> automatic declaration when authorized and genuinely ready
    -> manually approved release publication of exact verified candidate
```

Gemara: L1 guidance, L2 controls, L3 policy, L4 activities/evidence, L5 evaluation, L6 enforcement, L7 audit/review. Verify native schema support for each artifact and pin versions; if a local supplementary format is necessary identify it explicitly, never label an invented object as native Gemara. L7 review material may be generated automatically but do not invent human audit judgments. Use CUE for Gemara, Python for collectors/normalization/export, OPA/Rego for decisions, RDFLib/pySHACL for SPDX, JSON Schema for CDXA and internal contracts. Keep one canonical record; exporters must not make independent conformance decisions.

Separate machine-readable gates: `distributionReadiness`, `conformanceReadiness` (per standard), `declarationAuthorization`, `sbomQuality`, `interoperabilityStatus`, `releaseReadiness`, `publicationApproval`. FAIL, UNKNOWN, ERROR, stale or missing applicable evidence must not become PASS. For conditional requirements, NOT_APPLICABLE needs explicit justified applicability rule/evidence; do not use it as missing-data escape. Distinguish vulnerability presence vs quality of vulnerability management. Exporter failure does not itself imply ISO nonconformance but blocks completed PoC release under project policy. Record schema versions and immutable input digests.

## 5. Full checklist coverage and evidence model

Use official OpenChain Gen 2 v1 checklists dated 2025-08-18 as the baseline under review (34 questions for 5230, 35 for 18974). Re-verify the exact official item count, wording, order and clause references before treating the local mapping as authoritative. Local IDs `OC-5230-01..34` and `OC-18974-01..35` are NOT normative clause numbers. Do not silently change counts, drop requirements or redistribute copyrighted normative text without checking permission. If official revision differs, document and ask maintainer only when scope changes. Cover both standards independently, including program-level requirements and actual source/binary delivery, not only product security. No 68/69 percentage-based conformance claim.

For each item maintain: standard/revision and exact source locator; local ID; original concise paraphrase; applicability predicate; substantive assessment steps; required evidence type(s) and sources; owner; deterministic rule ID; human dependencies if any; freshness/expiry and invalidation; result and rationale; enforcement; mapping to technical controls and exporters. Categorize A fully automatic, B policy-bound automatic, C persistent human evidence, D exception-driven. Report counts only after actual classification; no arbitrary coverage percentages.

Evidence should record identity, acquisition method/tool/version, time, commit/run/release where applicable, artifact URI/digest, scope, validity, provenance and visibility. Human assertions are evidence of a statement, not automatic proof of all underlying facts. Reuse F01–F06 where semantically justified; require actual evidence of policy adoption, communication, competence review, adequate resources, operational procedures, licensing decisions and security operations. Define explicit checks for GitHub settings and actual operational history; inaccessible API or no data = UNKNOWN where relevant. Check both presence and substantive content, not just nonempty arrays. Enforce unique IDs, exact expected set, no duplicates, no stale or unrelated records. Bind judgments to relevant policy/inputs; invalidate selectively on changes, avoid unnecessary annual reviews for unrelated edits.

GitHub collectors: repository identity/default branch/visibility, owner and authority, policy files, Issues/PRs, private vulnerability reporting status (do not export confidential content), rulesets/branch protection, Dependabot settings and accessible alerts, workflow history, tags/releases, corrective actions and review records. Use minimum permissions; API denial is not PASS. Absence of reports differs from inability to observe reports. Persist public-safe records for >=3 years via release assets or other durable repository mechanism; Actions artifacts alone are insufficient. If a procedure requires real operational evidence not yet obtainable in a new project, report it honestly rather than simulate it as real.

## 6. Licensing, binary and SBOM engineering

### 6.1 Build and distribution

Commit real Cargo.lock. Pin Rust and tooling versions/checksums, Actions full commit SHAs, schema commits; document update procedure. Build `cargo auditable build --release --locked --target x86_64-unknown-linux-gnu`, execute smoke test, capture cargo metadata (full and target-filtered), rustc verbose version, runner/image identity, embedded audit data, ELF header/DT_NEEDED/interpreter/version requirements, native/static inputs and actual dependency licenses. Do not assume cargo-auditable proves exact final code composition; build/dev dependencies and optimized-away code must be distinguished. Capture runtime dependencies as external (e.g. glibc/libgcc_s if observed) rather than claim they are bundled or pin the user's runtime version to the build host. Review Rust std, compiler-builtins and static native inputs; identify gaps, no fictitious license or version. No musl/ARM/Windows/macOS.

Source and binary license obligations differ. Use cargo-deny, SPDX expression semantics (AND/OR/WITH), selected license branch, actual crate source license texts, notices and copyright; license compatibility depends on integration and distribution. Review native and toolchain material separately. Use limited approved obligation rules keyed to actual component/version/content and release scope. New license/obligation/modified content invalidates relevant approvals; unknown obligations block distribution. REUSE covers repository files, not automatically all binary distribution obligations. DCO enforcement on contributor commits, upstream contribution policy, no CLA. Preserve all third-party rights; include applicable license texts, NOTICE/attribution and required source/material; links alone may not satisfy obligations. Prevent public artifact upload of unreviewed binary or private content.

### 6.2 SPDX 3.0.1 source and binary SBOMs

Generate `sbom-source.spdx.json` from real locked source dependency resolution and `sbom-binary.spdx.json` from binary-associated build information plus ELF and native evidence. Binary SBOM currently uses `software_sbomType: build`; clearly disclose limitations rather than pretend to have complete runtime inventory. Validate official JSON-LD context/model/SHACL; pin hashes and record validator results. Include appropriate identifiers (PURL etc.), name/version, producer where known, license relations, dependency edges, author/tool/version/time, generation context, document identity/revision, and correctly scoped component/file digests. Use SHA-256 AND SHA-512 for actual binary and archive; record correct subjects for source archive hashes vs executable hashes. Do not use crate archive hashes to represent compiled objects. Avoid invented supplier, filename or version; distinguish external dependencies and actual delivery scope. Cross-check graph identities/edges against metadata and audit inventory, links against ELF, binary digests against actual distributed bytes, standalone vs in-archive SBOM equality. Verify archive paths safely (no traversal/symlinks escape/duplicate paths); do not execute untrusted artifacts in external verifier.

### 6.3 Guideline quality profiles (required for completed PoC, not automatically ISO requirements)

The maintainer selected published Telco 1.2 for the SPDX 3.0.1 experiment on 2026-12-02 JST. The following design records the earlier draft choice. Use the published text and the verification table for current M3 work. [Reference register](M3-PROFILE-BASELINES.md) · [Telco verification table](M3-TELCO-1.2-VERIFICATION.md)

Evaluate both SBOMs independently against SPDX 3.0.1 official model, OpenChain Telco SBOM Guide 1.2 **draft at previously inspected revision**, CISA 2026 Minimum Elements, BSI TR-03183-2 v2.1.0. Confirm current authoritative documents/version and fix exact revisions before implementation. Use profile-specific applicability; no false PASS from an unavailable validator. Three profile mappings are still incomplete. Use existing Telco validator and SPDX NTIA conformance checker where compatible; inspect actual CLI/version/exit semantics and test positive/negative fixtures; do not copy illustrative commands blindly. CISA 2026 may require new SHACL/semantic/operational checks; check upstream support first. Validate each normative/mandatory item separately from optional recommendations. Include all CISA data fields and operational requirements, not merely property existence. Verify signature author and subject, generation context, timestamp/tool, distribution and unknown/completeness handling. For BSI assess actual filename, deployable SHA-512, distribution license, executable/archive/structured properties and delivery scope conditional requirements against source. For Telco preserve correct license and relationship information including transitive coverage. Never fabricate values to pass validators. If formats cannot express a requirement faithfully, report explicit gap/UNKNOWN and do not claim full profile compliance.

Q1 structural, Q2 guideline, Q3 semantic, Q4 artifact consistency, Q5 authenticity/integrity. Record per profile and per requirement results, expected vs observed, applicability rationale, SBOM digest, validator and schema digest, timestamps. Map common controls to multiple guidelines in Gemara, separate from the 69 ISO questions. OPA quality gate requires all applicable mandatory requirements and required operational evidence. Verify replay using pinned data and as-of time. If a draft evolves, keep the baseline and report differences rather than silently re-labeling compliance.

## 7. Security and CRA-inspired policy

Daily operation uses six-hour schedule (currently `17 */6 * * *` UTC), push/PR and release checks. Monitor the latest **published** release's pinned SBOM/lock/native inventory, not merely main. Detect stale/missed runs; schedule delay/disable is possible. RustSec plus OSV/GitHub advisory sources and relevant native/toolchain/vendor sources; record database versions/digests and coverage. Separate tool error from finding and track advisory aliases, component/version/release, first awareness time (external report or scan), exploitation status, severity, disposition, evidence, owner, due dates, mitigation, communication and closure. Untriaged=0 objective. No automated unsupported Not Affected or risk acceptance. SPDX VEX where meaningful; bind product/config and validity, re-evaluate on change/advisory updates; risk acceptance/VEX generally max 90 days (review rules as applicable). No public Issue with embargoed/private details. Deduplicate public-safe exception Issues by stable keys; close only when verified resolved. No auto-merge dependency changes in initial PoC.

| Category | Triage objective | Remediation/mitigation objective |
|---|---|---|
| Actively exploited | 24h | without undue delay |
| Critical | 24h | 7 days |
| High | 72h | 30 days |
| Medium | 7 days | 90 days |
| Low | 14 days | 180 days |
| Unknown | 72h | according to assessment |

Project-specific SLOs, NOT legal CRA severity deadlines or guaranteed staffing. Block release on untriaged findings, affected Critical/High, overdue required actions, expired relevant evidence, scan failure, unresolved distribution/risk exceptions. Medium/Low per approved policy; retain documented justified decisions. A finding alone does not imply ISO 18974 program nonconformance.

CRA-inspired reporting **simulation only** under Regulation (EU) 2024/2847 Article 14: actively exploited vulnerability early warning 24h and notification 72h from awareness; final report 14 days after corrective/mitigating measure available. Severe security incident early warning 24h, notification 72h, final report one calendar month from incident notification. Verify exact legal text/conditions before implementing; record actual awareness/event anchor times with timezone, calendar month arithmetic and missing-anchor state; generate report drafts with synthetic data only, no authority submission. Noncommercial personal OSS context; actual CRA scope/obligations would require separate legal assessment; no CRA-compliant, CE marking or EU declaration claim. Latest-only support policy is not a claim of CRA support-period compliance. Use `CRA-inspired security controls`.

## 8. Assurance, declarations and signing

- Canonical result: Gemara L5 + linked assessment/evidence records (explicit version and canonical internal schema). Gemara L6 records enforcement, L7 review evidence; use real schema or clearly identified supplemental records.
- CDXA 1.7: generate all 69 requirement references, subject=project management program, assessor, claims, supporting evidence/rationale/results, appropriate affirmation only for actual authorized declarations. External SPDX SBOM references; no need to generate a CycloneDX SBOM merely for CDXA. Use official schema plus semantic/reference checks. No invented confidence scores. Include negative cases/counterclaims where model permits.
- SPDX 3.1: experimental exporter pinned to actual development/RC model revision; investigate Specification/Requirement/RequirementVerification/EvaluationResult and relationships in official model rather than guessing properties. Functional Safety Profile applicability to generic conformance is a research question. Validate SHACL and semantic suitability separately; no new extension required in the PoC, no mislabeling of safety claims. File `experimental-assurance.spdx31.json`. Map all representable items, record unsupported/partial concepts; schema compliance does not prove correct application.
- `semantic-mapping.json` and `semantic-gap-report.json`: compare actual generated documents to canonical record, per field and per requirement, classify exact/derived/partial/extension-required/unsupported with rationale, source and target locators. No fabricated perfect mapping; no round-trip requirement.

Automatic declaration is the selected formal project operating model, **not** a mandate to emit a claim now. Create authenticated standing delegation from maintainer: bind repository and subject/program scope, both standards (or explicit per-standard eligibility), actual adopted policy/controls/evaluator/workflow digests or approved immutable refs, issuance conditions, permitted principal, validity and revocation. Prefer authenticated GitHub change/approval with verifiable actor/commit; signed commit or equivalent strong evidence; a DCO trailer alone does not authenticate identity. Agent must not sign as maintainer. On relevant changes/expiry suspend delegation until renewed; do not demand a human approval for every routine evaluation. No actual formal declaration before complete applicable evidence and valid authorization. Validate both per-standard completeness and all required checks before a joint declaration. Include exact scope, standards versions, as-of, validity/review deadline, evidence manifest digest, policy/evaluator version, authorization reference and signer/workflow identity. Keep formal self-certification status distinct from preparation/readiness. OpenChain's acceptance of fully automated formal declarations has not been established; check official process and distinguish project self-issued statement from official registration. Do not automatically register with OpenChain or make an external claim without authorization. No fake human signature; CI OIDC signature authenticates workflow, not personal signature.

Maintain lifecycle status (NOT_DECLARED, READY, DECLARED, UNDER_REVIEW/SUSPENDED, EXPIRED) and signed current-state updates. Distinguish past signed facts from current validity; do not overwrite history or roll forward an annual program review just because CI reran. Invalidate on material change or discovered nonconformance; publish public-safe state and recovery history. Use in-toto/Sigstore via GitHub Artifact Attestations where supported, with separate build provenance and custom predicate for compliance/declaration. Verify subject digest, repo, expected workflow identity, source commit/ref, predicate type, trust root and signing time; pin trusted verifier independently. If official predicate type is unclear, use versioned project URI and describe format. No unsupported SLSA level claim.

## 9. GitHub Actions design and release controls

Prefer one multi-job evidence/assessment workflow with reusable logic; isolate privileged jobs. PR/untrusted inputs: read-only token, no signing or publication, no secrets, no privileged pull_request_target execution of PR code. Main/tag: restrict identity, trusted ref, verified commit reachable from approved main, pin actions by SHA; avoid shell interpolation of untrusted fields. Separate write permissions for issues, attestations (id-token/attestations), releases (contents:write). Never run untrusted artifact scripts in privileged jobs. Verify exact run ID/commit/digest on transfers; don't fetch ambiguous latest artifact. Protect policy/evaluator/workflow paths and release tag; configure repository rules as feasible for single maintainer, disclose limits. Review toolchain/network trust and dependencies; no unsafe `curl | sh`.

Stages: locked build/test; collect source/binary SBOM and obligations; validate official schemas and profiles; assess 69 items; enforce and create public-safe reports; independent exporters; attest evidence and declaration automatically on trusted run; verify; package candidate (only distribution-approved); tag-triggered candidate for completed PoC; manual publication approval via `release-review` environment or equivalent authenticated mechanism. Require reviewer TakashiNinjouji, prevent bypass where possible, allow self-review for single maintainer; confirm actual settings, not just YAML name. Bind approval to exact candidate manifest/commit; recheck freshness/gates at publication. Do not rebuild different bytes after approval. Automatic declaration must not wait on manual release approval except actual evidence of delivery where relevant. If first release evidence creates a genuine bootstrap dependency, resolve via separately approved development delivery or demonstrable actual operation; never fake history or silently weaken requirements. Report blockers clearly, even if they prevent real declaration on the first PoC release.

Diagnostics should remain available for failed checks; sanitize secrets and embargoed data, do not upload unapproved executables. Distinguish CI process failure from policy failure in Job Summary. Use scheduled checks for latest supported release and persist monitoring state; periodic signed current status. Normal release approval is human; no routine manual 69-item reviews. No auto-publish, no external registration, no force push or destructive changes by agent.

## 10. Release assets and external verifier

Target completed prerelease `v0.1.0-poc.1`, no tag until conditions met. GitHub autogenerated source ZIP/tar.gz with Cargo.lock, license metadata and supporting docs; one binary archive `selfcert-example-linux-x86_64-gnu.tar.gz`. Include in archive executable, LICENSE, LICENSES/, third-party original notices/license texts, additional materials/source if required, source reference with commit, binary SBOM (`sbom.spdx.json`, byte-identical to standalone), build-info and checksums. Do not claim external libc is bundled. Document runtime requirements/GLIBC ABI observed.

Standalone assets (final names may be normalized, document mapping):
- `sbom-source.spdx.json`, `sbom-binary.spdx.json` and validation reports for SPDX/Telco/CISA/BSI per source/binary, semantic checks, mapping, validation provenance.
- `build-provenance.json` or authentic bundle(s); `vulnerabilities.json` and applicable `vex.spdx.json` (no fabricated VEX).
- `gemara-controls.json`, `gemara-evaluation.json`, separate checklist catalog/log, conformance-5230.json and conformance-18974.json, public-safe enforcement/review records.
- `assurance.cdxa.json`, `experimental-assurance.spdx31.json`, `semantic-mapping.json`, `semantic-gap-report.json`.
- `selfcert-compliance-evidence.tar.gz` (public policy, evidence, evaluation inputs, schemas/versions or references, reports, verification instructions), manifest, SHA256SUMS and SHA-512 as applicable, signed bundles, verification report.
- `self-certification-declaration.json` **only if real authorized conformance demonstrated**. Publish explicit NOT_DECLARED status otherwise, not a fake declaration. A development release is not a completed PoC unless requirements met.

Avoid self-referential hashes: internal manifest covers payload excluding itself; external manifest covers final archive/assets; attest external manifest and relevant subjects, keep signatures/reports outside their own hashed subject as needed. Third-party verifier must establish independently chosen trusted repo/workflow/policy, validate signatures and expected commit, verify manifest and archive, replay rules with pinned evidence/time/advisory snapshots, validate schemas/profile reports, compare canonical and exported content, evaluate current status/freshness independently. No executing untrusted release code; verifier distributed with pinned trusted version, not only same CI job. `gh attestation verify <subject> --repo TakashiNinjouji/selfcert-example` is a starting point, not sufficient alone; verify additional signer/predicate/ref/subject constraints with actual CLI version. Explain limits of private policy replay and first-party evidence.

## 11. Work plan, milestones and acceptance criteria

The table preserves the design's work breakdown. Implementation and verification states are tracked separately. [Experimental roadmap](ROADMAP.md) · [PoC acceptance criteria](ALPHA-COMPLETION.md)

Use GitHub Issues, small reviewable PRs, and one milestone `v0.1.0-poc.1`. The IDs below consolidate the previously agreed A01–A37; do not treat them as passed until verified. A22 is superseded by manual publication approval. Work in dependency order but parallelize independent schema research and mapping where useful. The first deliverable is an actual CI run and actionable diagnostics, not a new architecture proposal.

| Milestone | Acceptance IDs | Tasks and exit criteria |
|---|---|---|
| M1 Bootstrap | A01 | Inspect/create repo only with authorization; import baseline if needed; fix initial AGENTS instructions; generate and commit real Cargo.lock; pin toolchain; run build/tests and CI; retain actual logs. No release tag. |
| M2 Supply chain | A02–A05, A18, A32–A33 | REUSE, actual source/binary SPDX, official SHACL, native/static inventory, selected licenses and obligations, inspected distributable archive and hash consistency. |
| M3 SBOM quality | A28–A31, A34–A37 | Exact guideline revisions, all mandatory/applicable item mappings, independent source/binary profile validation, provenance, SBOM signature, Gemara integration, OPA gate, replay. |
| M4 Conformance | A06–A07, A14–A17, A19 | Audit all 69 mappings, substantive rules, effective policy, GitHub API evidence, CUE, OPA, expiry/invalidation; genuine first-party facts vs operational records. |
| M5 Security/enforcement | A12, A20–A21, A25 | Latest release monitoring, actual advisory lifecycle, CRA simulation, enforce/notify/deduplicate, durable current state and annual review. |
| M6 Interoperability | A08, A11 | CDXA and pinned experimental SPDX 3.1, schema + semantic checks, gap report, synthetic private-policy scenario. |
| M7 Trust and replay | A09–A10, A23–A24, A26–A27 | Authenticated standing delegation, signed build/assessment/status/declaration, independent verifier and positive/negative/recovery end-to-end tests. |
| M8 Publication | A13, A22 | All required technical and research gates, actual scope conformance decision, exact candidate approval, prerelease with complete assets; no publication without maintainer approval. |

### Acceptance test matrix

| Scenario | Expected behavior |
|---|---|
| Real normal case with all applicable evidence, verified delegation | Deterministic assessment READY; automatic signed declaration; publication still awaits approval |
| Synthetic normal case | Demonstrates same logic but marked TEST_ONLY; must not sign as a real declaration or publish a real release |
| Missing or duplicate checklist item | Block declaration even if all other items pass |
| Pending, stale, invalidated or unrelated human evidence | UNKNOWN/block affected claims; targeted review request |
| Unknown/new license, missing notices, wrong selected license, incomplete native inputs | Block distribution; identify affected component and obligations |
| Bad SPDX model, missing profile requirement, unsupported/absent validator | Fail/unknown relevant quality gate; no false profile PASS |
| Wrong SBOM hash, wrong ELF link, swapped artifact, archive traversal | Reject before publication |
| Untriaged vulnerability, expired VEX, stale advisory feed, overdue action | Apply security/release policy; distinguish program conformity from finding |
| CRA awareness or corrective-date missing | Explicit pending/unknown deadline as applicable, never invent an anchor |
| CDXA/SPDX 3.1 schema failure or semantic gap | Report exporter status; do not relabel ISO status; block completed PoC as appropriate |
| Unauthorized repo/workflow, modified policy, revoked delegation, wrong attestation subject | Refuse real declaration/publication |
| PR/fork attempts to trigger privilege | No write, signing, publication or secret exposure |
| Release approval absent or applies to another digest | No publication |
| Monitoring detects newly invalid evidence or missed schedule | Current status suspended/unknown as appropriate, preserve historical statement |
| Correction and new verified evidence | Re-evaluate deterministically, restore only when applicable requirements and authorization satisfied |

Report tested versus expected status with run URL/commit and evidence digests. Do not count fixture passes as real conformance. Test OPA policy (including fail-closed behavior), schema validators and exporter references independently. Require at least one genuine end-to-end CI success before claiming completed PoC. If actual ISO readiness cannot yet be established due to genuine evidence gaps, document the blocker explicitly; do not silently reduce scope or substitute test data.

## 12. Getting started with GitHub and the agent

1. Inspect the intended remote first. If it exists, clone it and review history, current branch, open PRs and CI status. If absent, maintainer may create an initially public **development** repository (no conformance claim). Use the supplied archive only as baseline, not as an automatic overwrite.
2. Keep source references, design decisions and actual status in the repository. Read `AGENTS.md` and apply REUSE to new files.
3. On WSL2 Ubuntu use Linux filesystem, e.g. `~/src/github.com/TakashiNinjouji/selfcert-example`. For the maintainer's own commits only, configure local Git name/email from section 2, use `git commit -s` when able to attest DCO. Do not set global identity or use someone else's sign-off. Verify `gh auth status` before any write.
4. First PR: baseline inventory + Cargo.lock + fixed tool versions + diagnostic CI. Run `cargo generate-lockfile`, `cargo build --locked`, `cargo test --locked`, `cargo run --locked` and `python -m unittest discover -s tests -v`. Use actual environment/tooling; if unavailable report blocker rather than simulate success. Configure Issues/private vulnerability reporting and release environment/rulesets with maintainer authorization. Observe first GitHub Actions run before changing large parts of system.
5. Maintain per-issue work loop: inspect code and primary docs, propose bounded change, implement and test, update mappings/docs, push branch/PR if authorized, examine CI logs, record actual results and next blockers. Never claim tests that did not run. Update `docs/IMPLEMENTATION-STATUS.md` and `docs/ALPHA-COMPLETION.md` with verified evidence and superseded decisions. No force push, no unapproved merge or release. No automatic self-certification registration with an external organization.

### Agent starter prompt

> Read `AGENTS.md`, `docs/HANDOFF.md`, `docs/ALPHA-COMPLETION.md`, `docs/IMPLEMENTATION-STATUS.md` and the actual repository. Treat HANDOFF as confirmed design intent and repository/run evidence as current implementation truth. Start M1: verify repository status and baseline, resolve Cargo.lock, toolchain and CI diagnostics, run tests and report actual results. Create a focused PR or patch with DCO and REUSE respected. Do not publish, declare conformity, invent evidence, or remove safety gates merely to turn CI green. Continue M2/M3 after actual build evidence exists. Ask only about material changes to agreed policy, missing human facts or privileged actions not already authorized. Summarize each change, tests run, run URLs/commit, limitations and remaining acceptance criteria.

## 13. Authoritative references to pin and verify

These are implementation starting points from the prior consultation; this handoff did not re-fetch them. Verify availability, exact revision, normative conditions and tool compatibility before making claims. Maintain a lock/reference manifest with URL, revision, digest, retrieval date and license; respect source document licenses.

| Topic | Primary reference |
|---|---|
| OpenChain 5230 | https://openchainproject.org/license-compliance |
| OpenChain 18974 | https://openchainproject.org/security-assurance |
| Official checklist baseline | https://github.com/OpenChain-Project/Reference-Material/tree/53c2d2122f3cede7668917e65ff194db77c26a0c/OpenChain-Standards-Self-Certification/Checklist |
| OpenChain policy template | https://openchainproject.org/news/2025/06/05/policy-template-updated |
| Gemara | https://gemara.openssf.org/ ; https://github.com/gemaraproj/gemara/tree/v1.6.0 |
| SPDX 3.0.1 | https://spdx.github.io/spdx-spec/v3.0.1/ ; https://spdx.org/rdf/3.0.1/spdx-context.jsonld ; https://spdx.org/rdf/3.0.1/spdx-model.ttl |
| SPDX 3.1 experimental | https://spdx.github.io/spdx-spec/v3.1-dev/ (pin real revision) |
| CDXA | https://cyclonedx.org/capabilities/attestations/ ; https://github.com/CycloneDX/specification |
| Telco draft | https://github.com/OpenChain-Project/Telco-WG/blob/main/OpenChain-Telco-SBOM-Guide_1.2_DRAFT_EN.md |
| Telco validator | https://pypi.org/project/openchain-telco-sbom-validator/ |
| CISA 2026 | https://www.cyber.gov.au/publication/2026-minimum-elements-for-a-software-bill-of-materials-sbom |
| BSI TR-03183 | https://bsi.bund.de/dok/TR-03183-en |
| SPDX conformance checker | https://github.com/spdx/ntia-conformance-checker |
| CRA | https://eur-lex.europa.eu/eli/reg/2024/2847/oj |
| REUSE | https://reuse.software/spec/ |
| Apache-2.0 | https://www.apache.org/licenses/LICENSE-2.0 |
| DCO | https://developercertificate.org/ |
| Cargo metadata | https://doc.rust-lang.org/cargo/commands/cargo-metadata.html |
| cargo-auditable | https://github.com/rust-secure-code/cargo-auditable |
| RustSec | https://rustsec.org/ |
| OPA | https://www.openpolicyagent.org/docs/ |
| GitHub attestations | https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations ; https://github.com/actions/attest |
| GitHub CLI verifier | https://cli.github.com/manual/gh_attestation_verify |
| in-toto | https://in-toto.io/ |
| Sigstore | https://docs.sigstore.dev/ |

## 14. Open issues identified at the handoff baseline

Subsequent results are tracked in the current project documents. [Implementation status](IMPLEMENTATION-STATUS.md) · [Experimental findings](FINDINGS.md)

- Actual repository existence, access, settings, owner authentication and maintainer-adopted policy/delegation are not verified. The user supplied identity, not credentials. Never request or embed secrets in the handoff.
- Actual Cargo.lock, Rust version, resolved licenses and native inputs are unknown; do not pre-approve unidentified components. Actual dependency distribution review remains pending.
- Verify all 69 checklist mappings against official source and actual program operation. Item counts alone do not establish coverage. Current record templates do not prove operation.
- Validate real SPDX 3 and Gemara outputs against official pinned models. CDXA and SPDX 3.1 exporters not implemented. External profile requirements and exact CISA/BSI/Telco mapping/status must be verified from primary materials. If guideline versions change, document drift.
- Fully automatic project declaration is desired, but official OpenChain process acceptance is unconfirmed. Clarify terminology and actual procedure; if a mandatory human affirmation remains, surface this conflict rather than falsely asserting official certification.
- CRA-inspired reporting is synthetic only, not a regulatory compliance claim. Validate all legal anchors and current official texts. Operational feasibility of SLOs and evidence retention must be demonstrated.
- The agreed goal is real conformance where possible, not guaranteed by schedule or by the existence of code. No completed release, real GitHub CI or valid signed declaration exists in the baseline evidence.

**Definition of done:** reproducible actual CI evidence for agreed A01–A37 (A22 amended), truthful per-standard assessments, authenticated automatic declaration only where justified, independently verifiable source/binary SBOMs and assurance evidence, manual approval of exact release assets, and documented limitations. Keep `v0.1.0-poc.1` until this goal is achieved; use milestone/commit identifiers for intermediate snapshots.
