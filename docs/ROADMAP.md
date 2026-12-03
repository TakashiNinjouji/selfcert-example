# Experimental roadmap

Target release: `v0.1.0-poc.1`. Implementation status describes what exists in the repository. Verification status describes what ran and what the result supports. A milestone can contain experimentally verified parts while other acceptance criteria remain open.

Acceptance IDs refer to the [PoC criteria](ALPHA-COMPLETION.md). Run and artifact references appear in the [implementation status](IMPLEMENTATION-STATUS.md). Maintainer decisions and the target design are recorded in the [handoff](HANDOFF.md).

## M1 Development and CI Baseline

- **Objective.** Establish a repeatable x86-64 GNU build and a technical CI job that preserves usable diagnostics.
- **Implementation.** Implemented. Cargo.lock, Rust, Python dependencies, Actions and the validation inputs are pinned.
- **Verification.** Experimentally verified. Main CI built and smoke-tested the executable and uploaded evidence after PR #1 merged. A historical failure exposed the original diagnostic loss. The replacement failure-upload step was skipped in successful runs. [M1 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46753670909)
- **Acceptance.** A01.
- **Open question.** How reliably do the failure diagnostics survive bootstrap failures and runner changes?

## M2 Software Supply Chain Evidence

The worksheet records which scoped evidence is ready for maintainer review
and which rows require further attribution or candidate inspection. The
local package attempt stopped at the pending obligations review.
[Distribution review worksheet](M2-DISTRIBUTION-REVIEW.md)

- **Objective.** Generate source and build SPDX 3.0.1 SBOMs and bind their scope to the compilation and the distributed bytes.
- **Implementation.** Partially implemented. The pipeline collects Cargo, ELF, digest and license-document evidence. It compares locked package identities and edges, identifies embedded observations, and distinguishes external ELF links. A gated packaging path and archive verifier are present.
- **Verification.** Both SBOMs passed the official SHACL model and local consistency checks. Main CI uploaded evidence after PR #2 merged. A local follow-up captured two installed Rust notices and linked archive members and startup objects to a byte-identical diagnostic build. Archive verification used synthetic fixtures. [M2 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360) · [Distribution evidence](M2-DISTRIBUTION-EVIDENCE.md)
- **Acceptance.** A02–A05, A18, A32–A33.
- **Open questions.** Which Rust and native static linker inputs can be traced to the executable? Which original notices and source or other materials must accompany distribution? How can reviewers inspect an actual candidate under the existing distribution and release controls? [Binary review procedure](BINARY-RELEASE.md)

## M3 SBOM Quality Assessment

- **Objective.** Assess each SBOM independently against versioned guidance, record applicability and gaps, and demonstrate replay.
- **Implementation.** Partially implemented. Local consistency checks produce source and build results. Published Telco 1.2 is the selected assessment baseline and its verification table is in review. Telco, CISA 2026 and BSI TR-03183-2 v2.1.0 results are `UNKNOWN`. The selected rules and local consistency results are also written as a Gemara Control Catalog and Evaluation Log, which covers part of A35. Each profile stays `Unknown` there. SBOM signatures and the OPA gate are pending.
- **Verification.** Local consistency checks ran on real build artifacts in CI. The published Telco text, comparative draft and supplied CISA and BSI PDFs are pinned. Primary-source applicability tables are ready for review. A local run recorded results for eight selected profile rules on each SBOM. Complete assessment and independent replay are pending. [Initial results](M3-INITIAL-MEASUREMENTS.md) [Quality checker](../scripts/sbom_quality.py) · [M2 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360) · [Profile research](M3-PROFILE-BASELINES.md)
- **Acceptance.** A28–A31, A34–A37.
- **Open questions.** Which exact revisions and mandatory items apply to source and build evidence? Which requirements need evidence outside an SBOM? How should validator failure, missing data and genuine inapplicability be distinguished? [Quality design](HANDOFF.md#63-guideline-quality-profiles-required-for-completed-poc-not-automatically-iso-requirements)

## M4 Continuous Conformance Assessment

The pinned checklist correspondence covers 34 license compliance and 35
security assurance questions. Local wording gaps and scope decisions are
recorded for the rule design phase. The first two rules inspect the date of
the latest completed review, with the same 18-month rule for both standards.
Both results are `UNKNOWN` on the empty real history.
[Checklist crosswalk](M4-CHECKLIST-CROSSWALK.md) · [Date checks](M4-REVIEW-DATES.md)

The language-independent core of this milestone is extracted into a
reusable kit. Other projects can apply the 69-control catalog, the
evaluator and the templates without the Rust sample. [Kit](https://github.com/TakashiNinjouji/selfcert-kit)

- **Objective.** Trace both OpenChain checklists to adopted policy and real operational evidence, then evaluate rules with explicit freshness and applicability.
- **Implementation.** Partially implemented. The repository has checklist paraphrases, two kinds of Gemara catalogs and logs, and a review-record checker. The Gemara Guidance Catalog is the source of the checklist, the evaluator reads the Control Catalog generated from it, and the decision reads the Evaluation Log. The policy and gates are exported to the experimental Gemara Policy and Enforcement Log schemas, which covers part of A15. Maintainer reviews are also written as Gemara Evaluation Logs, one per reviewer, and the selfcert-pvtr plugin evaluates from these logs and the Policy. Effective requirements, GitHub evidence collectors and substantive OPA rules are pending.
- **Verification.** CUE validation and fixture checks for missing, changed and negative review evidence passed. In CI on the branch with the 2026-12-03 records, 67 items were `Passed`. The two completeness affirmations remain `Needs Review` because no affirmation is recorded. The selfcert-pvtr Privateer plugin, evaluating from the Policy and the review logs, matched all 69 results on the sample and the kit example. [Checklist mapping](../compliance/checklist.json) · [Assessment tests](../tests/test_checklist.py)
- **Acceptance.** A06–A07, A14–A17, A19.
- **Open questions.** Do local fields preserve the meaning and applicability of each original question? Which reviews can be reused after an input changes? How should inaccessible operational evidence be recorded?

The Q17 check binds one development RustSec report to its exact checkout.
The maintainer still reviews detection coverage and the method used.
[Q17 scan evidence](M4-VULNERABILITY-DETECTION.md)

## M5 Security and Enforcement

- **Objective.** Monitor supported releases and route findings, expired evidence and unresolved issues through traceable enforcement and recovery.
- **Implementation.** Partially implemented. RustSec scans run in CI against the checkout. The six-hour workflow is configured, and synthetic CRA deadline scenarios produce simulated results. Each supply event and monitoring run appends a record to the `evidence` branch, which the `supply` and `monitor` checks read. When the schedule does not run, the maintainer can run the same monitoring by hand on `main`. The scheduled observer resolves the latest published release and records the RustSec result for its immutable Cargo.lock. Exception tracking and lifecycle updates remain open. [Release monitor](M5-RELEASE-MONITOR.md)
- **Verification.** CI ran dependency scans and the synthetic scenario. Local tests exercised deadline calculations. The local observer returned `NO_TARGET` and fixtures exercised release scans. GitHub started the first scheduled run on 2026-12-02 at 21:41 UTC and it wrote a signed monitoring record. [Scheduled run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46976967754) Before that, a manual monitoring run on `main` at `7d7e054` wrote and signed the first monitoring record, and `monitor` passed. [Run 46964864586](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46964864586) Regular scheduled runs, vulnerability triage and corrective-action replay remain unverified. [CI workflow](../.github/workflows/ci.yml) · [Synthetic events](../examples/cra-events.json)
- **Acceptance.** A12, A20–A21, A25.
- **Open questions.** How should advisory findings be distinguished from inaccessible feeds and failed scans? What public-safe evidence demonstrates an exception was resolved?

## M6 Interoperable Assurance

- **Objective.** Export canonical assessment results and evidence references to CDXA and experimental SPDX 3.1, with explicit semantic gaps.
- **Implementation.** Partially implemented. The kit exports all 69 items to CDXA, and an unsigned experiment covers development RustSec evidence for Q17. On `main`, the exported file is signed from outside with a GitHub artifact attestation. The CDXA signature fields stay empty. The SPDX 3.1 exporter and the synthetic private-policy scenario remain open. [Kit export mapping](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/CDXA.md)
- **Verification.** The local Q17 export passed the pinned CycloneDX 1.7 JSON schema and a source projection check. In CI on `9ae4114`, the sample and minimal-example exports passed the pinned schema and a rebuild check, with answers and results preserved as properties. Schema validity does not establish that the mapping preserves meaning. [Mapping and measurements](M6-CDXA-Q17.md) [Assurance design](HANDOFF.md#8-assurance-declarations-and-signing) · [Experimental findings](FINDINGS.md)
- **Acceptance.** A08, A11.
- **Open questions.** Which claims retain the same meaning in both models? Which references can an external verifier resolve when policy inputs are restricted?

## M7 Verifiable Self-Certification

- **Objective.** Bind evidence, workflow identity, scope and authorization, and let a third party verify the resulting assessment and declaration lifecycle.
- **Implementation.** Partially implemented. A local digest manifest, archive verifier and gated draft attestation steps exist. Each passed evaluation of `main` is signed with a GitHub artifact attestation, copies of the signed files are kept on the `evidence` branch, and a script verifies them and can write a Gemara Audit Log of the result. [Verification steps](VERIFY-EVIDENCE.md) Authenticated standing delegation, declaration issuance and independent replay remain open.
- **Verification.** Local manifest checks and archive fixtures passed, including executable tampering. A local Q17 replay used a separate clone and saved evidence and rejected modified inputs. On `main` at `6f25d6f`, signing succeeded, the signature was recorded in Rekor and verification in the job passed. [Run 46954110095](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46954110095) The first monitoring record was signed the same way. Independent verification and replay outside CI, authorization verification and signing through the kit workflow from another repository remain unverified. [Q17 replay](M7-Q17-REPLAY.md) [Manifest](../scripts/manifest.py) · [Archive tests](../tests/test_binary.py)
- **Acceptance.** A09–A10, A23–A24, A26–A27.
- **Open questions.** How should verifiers confirm authorization freshness, exact source and workflow identity, and access to the required evidence? What evidence is sufficient for the OpenChain process?

## M8 Integrated PoC Release

- **Objective.** Integrate the validated evidence and release assets for `v0.1.0-poc.1`, with manual approval of the exact publication candidate.
- **Implementation.** Partially implemented. A gated draft job exists. The decision script keeps release readiness `BLOCKED` and declaration status `NOT_DECLARED`.
- **Verification.** Pending for an actual integrated candidate and release. Main CI evidence describes the development workflow. [Decision script](../scripts/decision.py) · [Release procedure](BINARY-RELEASE.md)
- **Acceptance.** A13, A22 and the preceding applicable PoC criteria.
- **Open questions.** How can the first candidate establish durable delivery evidence while preserving the existing readiness and approval gates? How should a reviewer confirm that the exact reviewed bytes are published?
