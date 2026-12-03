# PoC implementation status

Status through PR #49 on 2026-12-03 JST. The target is `v0.1.0-poc.1`. The current reports show `NOT_DECLARED` and `BLOCKED`. CI success records a technical result for the tested revision. [PoC acceptance criteria](ALPHA-COMPLETION.md) · [Roadmap](ROADMAP.md)

## Current figures

Figures from the main run after PR #49 on `389572a`, unless stated otherwise.

| Figure | Value | Source |
| --- | --- | --- |
| Checklist items `Passed` | 67 of 69: 33 of 34 for ISO/IEC 5230, 34 of 35 for ISO/IEC 18974 | [Run 47012383073](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47012383073) |
| Items `Needs Review` | OC-5230-33 and OC-18974-34, the completeness affirmations; reported as `Unknown` before the Gemara inputs change | [Branch run 47047853278](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47047853278) |
| Items `Failed` | 0 | Same run |
| Manual and hybrid items | 54 manual, 15 hybrid | [Checklist mapping](../compliance/checklist.json) |
| Technical checks | Six gating checks passed; `supply` and `monitor` passed | Same run |
| Decision | `NOT_DECLARED`, release `BLOCKED` with four blockers: `CHECKLIST_INCOMPLETE`, `SBOM_QUALITY_NOT_PASSED`, `AUTHORIZATION_VERIFICATION_NOT_IMPLEMENTED` and `INDEPENDENT_VERIFICATION_NOT_COMPLETE` | [scripts/decision.py](../scripts/decision.py) |
| Signing | Each passed evaluation of `main` is signed; first signed on `6f25d6f` | [Run 46954110095](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46954110095) |
| Monitoring records | First from a manual run on `main` at 2026-12-02T20:36:27Z, then from the first scheduled run at 21:41Z; the schedule had not run since 2026-12-01 | [Manual run 46964864586](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46964864586) · [Scheduled run 46976967754](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46976967754) |
| Gemara documents | Used by the evaluation: checklist and technical catalogs and logs (L2, L5). Also written and validated: SBOM quality catalog and log, capabilities and threats (stable schemas); guidance, policy, enforcement and audit logs (experimental) | Same run |
| Python tests | 137 passed | [Branch run 47054091514](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47054091514) |
| Privateer plugin | selfcert-pvtr at `671b7c6` matched all 69 results on the sample and the kit example, and in three synthetic scenarios with `Failed` and `Unknown` items | [Branch run 47061155962](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47061155962) |

Verify a signed evaluation with `python scripts/verify_evidence.py --commit <sha>`. [Verification steps](VERIFY-EVIDENCE.md)

## PoC prerelease version

Cargo and `VERSION` identify the package as `0.1.0-poc.1`. The draft
release job uses the tag `v0.1.0-poc.1`. The A01–A37 acceptance table
continues to apply.

Local verification on the version change passed 57 Python tests, all six
technical checks, the pinned Gemara validations and `actionlint`.
`cargo metadata --locked` and both validated SPDX 3.0.1 SBOMs show the
new package version. The local decision remained `BLOCKED` and
`NOT_DECLARED`. The main push following PR #23 passed on `ec1d2b1`.
[Main run 46862302826](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46862302826)

## Policy version 1.0

Version 1.0 describes two supply tiers, role-holder participation,
policy awareness, and pre-supply license and security review. It also
defines the review, resource and evidence-retention procedures.
On 2026-12-03 the maintainer answered `yes` for 17 items whose evidence is
the policy, the procedures, `SECURITY.md` and `CONTRIBUTING.md`, with a
rationale and the digests of the reviewed files. Later that day, with the
supply records and the merge gate in operation, the maintainer adopted
version 1.0 in OC-5230-01 and OC-18974-01 and answered `yes` for the four
binary procedure items. A local evaluation reported these 23 items
`Passed`.

The maintainer then approved the participant register (competence,
awareness of version 1.0 and resources), the operations record (inquiry
channel tests, legal and security expertise routes, the first metrics,
five improvements, and dated threat and process reviews) and the revised
`THREATS.md`. The public issue channel was tested with issue #35. The
private reporting channel was checked publicly only, without a report.
The maintainer answered `yes` for 40 more items, including nine that pair
a procedure review with the `supply` check. 63 answers are `yes`. The six
pending items are OC-18974-20 and OC-18974-33, which need the first
scheduled monitoring record, OC-18974-35 and OC-5230-34 on completed
program reviews, and the two completeness affirmations.

Because the schedule has not run, the maintainer added one sentence to the
monitoring paragraph of `compliance/PROCEDURES.md` allowing a manual
monitoring run on `main`. The change invalidated the 31 `yes` reviews that
cite the procedures, and the maintainer re-recorded them with the new
digest. The maintainer then recorded completed program conformance reviews
for both standards on 2026-12-03, with the next due on 2027-12-03, and
answered `yes` for OC-18974-20, OC-18974-33, OC-5230-34 and OC-18974-35.
The manual monitoring run on `7d7e054` wrote and signed the first
monitoring record. On the branch with these records, `supply` and
`monitor` passed and 67 items were `Passed`. The two completeness
affirmations, OC-5230-33 and OC-18974-34, remain `Unknown` because no
affirmation is recorded. The decision remained `NOT_DECLARED`.
[Monitoring run 46964864586](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46964864586) · [Branch run 46965390983](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46965390983)

Before adoption, the maintainer must confirm the pre-supply process,
choose durable storage for supply records and confirm how failed checks
will keep a PR unmerged or a release unpublished. GitHub currently
requires a passing `evaluate` check for merges. Durable per-supply
records and automatic stops based on available resources are pending.
[Procedures](../compliance/PROCEDURES.md) · [Settings observations](FINDINGS.md#two-tier-supply-policy)

Local validation on the policy draft passed 57 Python tests
(`python -m unittest discover -s tests -v`), standalone `reuse lint`,
the six checks in `python scripts/run_checks.py`, four pinned Gemara
validations and `actionlint`. `python scripts/assess_checklist.py --as-of
2026-12-02` still reported 69 pending answers. The decision remained
`BLOCKED` and `NOT_DECLARED`. The main push following PR #24 passed on
`3520205`. [Main run 46870707790](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46870707790)

## Reusable kit

The language-independent core now lives in `kit/`. The checklist index
and the Gemara v1.6.0 catalog of 69 controls are defined once. The
catalog is generated from the index and checked in CI. The sample
project keeps its evidence mapping in `compliance/checklist.json` and
its paths and settings in `selfcert.json`. Its Q17 RustSec and binary
approval checks remain project hooks, and its SBOM quality gate remains
a project blocker.

A one-time comparison with the previous evaluator gave identical
results for 15 scenarios. They covered pending, negative, technical
failure, digest, reviewer, record template, binary, Q17, conformance
date and completeness cases, plus both decision paths. The main push
following PR #25 passed on `6c2e53d`, including the technical checks and
the Gemara validation of the generated catalog and log. All 69 reviews
remain `pending`.
[Main run 46883393735](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46883393735)

`kit/init.py` copies concise policy, procedure, mapping and record
templates into a project without overwriting existing files. Tests
created a project from the templates, evaluated all 69 items as
`Unknown`, and turned one policy item `Passed` with a valid review. The
templates are dedicated to the public domain under CC0-1.0. The main push
following PR #26 passed on `c90befb` with 67 Python tests.
[Main run 46891153478](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46891153478)

The evidence mapping can name the record fields an item requires and add
evidence only under a condition. The sample project requires binary
approval only when a binary is distributed, and nine operations items
name their required field. `kit/review.py` shows what an item needs and
records a maintainer review with computed digests. The procedures now
define three storage layers: workflow artifacts, an append-only
`evidence` branch, and release attachments. The `evidence` branch is not
yet implemented.

`.github/workflows/selfcert.yml` is a reusable workflow with read-only
permissions. It checks out the caller and the kit at a given ref,
evaluates and decides in the project directory, validates the catalog and
the Evaluation Log against the pinned Gemara v1.6.0 schema with CUE
v0.15.1, and uploads `selfcert-evaluation`. `kit/examples/minimal/` is
the `init` output for `example` and `example-maintainer`, under CC0-1.0.
The non-required `kit-example` job in `ci.yml` evaluates it with the
workflow at the tested commit. In a manually dispatched run on
`ed72182`, the job checked out the kit at that commit, matched the pinned
Gemara commit and passed both CUE validations. All 69 example items were
`Unknown`, the decision stayed `NOT_DECLARED` and `BLOCKED`, and
`selfcert-evaluation` held the log, `readiness.json` and
`decision.json`. `evaluate` passed in the same run.
[Run 46923708754](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46923708754)

`kit/export/cdxa.py` exports all 69 items from `readiness.json` and the
Evaluation Log to unsigned CycloneDX 1.7 attestations and validates them
against the pinned official schema. The Q17 experiment now uses its schema
pins and validator. Maintainer reviews and CI checks are separate
assessors, and gating and item-only checks are separate CI attestations.
Results, answers and exit codes are properties. Conformance, affirmation
and signatures stay empty. [Mapping](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/CDXA.md)

In a manually dispatched run on `9ae4114`, the pinned schemas matched
their digests, and both `evaluate` and `kit-example` exported a
schema-valid CDXA that passed `check`. The sample export kept 63 `yes`
and 6 `pending` answers with 63 `Passed` and 6 `Unknown` results, and
recorded `monitor` as `item-only` with exit 127. The minimal example kept
69 `pending` answers. All 88 Python tests passed, including six export
tests. The export is digested in supply records.
[Run 46941460676](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46941460676)

The reusable workflow has an optional `attest` input. When it is true,
a separate job signs the Evaluation Log, `readiness.json` and the export
with the caller's `id-token` and `attestations` permissions. The minimal
example does not attest. In the run below, its skipped `attest` job did
not require these permissions from a caller that grants `contents: read`.
Signing through the kit workflow, called with `attest: true` from another
repository, is unverified.

## Gemara reference exports (M4)

`kit/evaluate/catalog.py` now generates a Gemara Guidance Catalog with one
guideline per checklist question in two groups, one for each standard,
and links each of the 69 controls to its guideline. `kit/export/gemara.py`
writes the project's Policy and an Enforcement Log on each evaluation.
The Policy has 69 assessment plans, the maintainer review method, eight
technical-check methods, the release and declaration gates, and 11
assessment requirement modifications for project-specific instructions.
The Enforcement Log records both gates as `Enforced`, each citing the two
open completeness items. The Guidance Catalog, Policy and Enforcement Log
schemas are experimental in Gemara v1.6.0. The Guidance Catalog has since
become the checklist source; the Policy and Enforcement Log are still not
read. [Gemara inputs](#gemara-catalogs-and-log-as-inputs-m4) In CI on the branch and on `main`
after PR #47, all three passed the pinned CUE validation in this
repository and in the kit example, 118 Python tests passed and the result
stayed at 67 of 69. [Main run 46992956569](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46992956569) · [Feedback drafts](GEMARA-FEEDBACK.md)

## Gemara SBOM quality, threats and audit log (M3, M5, M7)

`scripts/gemara_sbom.py` writes a Control Catalog with one control for
local consistency and one for each of Telco 1.2, CISA 2026 and BSI
2.1.0, with 15 requirements read from the selected rules, and an
Evaluation Log from `sbom-quality.json`. Each profile stays `Unknown`
because only selected rules are checked, and the quality gate is
unchanged. `scripts/gemara_threats.py` turns the six rows of
`compliance/THREATS.md` into a Threat Catalog with a six-entry Capability
Catalog, and four technical controls now link the threats that their
treatment names. `scripts/verify_evidence.py` gained `--latest`,
`--audit-log` and `--auditor` and writes a Gemara Audit Log, including on
failure. CI writes one with `--digests-only` for the latest signed record.
All five documents passed the pinned CUE validation on the branch and on
`main` after PR #49, 130 Python tests passed and the result stayed at 67
of 69. [Branch run 47010585757](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47010585757) · [Main run 47012383073](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47012383073)

## Gemara catalogs and log as inputs (M4)

The kit's own checklist index was removed. The Guidance Catalog (L1) is
now the source of the 69 questions, with the pinned OpenChain sources and
their digests in `kit/guidance/sources.json`. `kit/evaluate/catalog.py`
generates the Control Catalog (L2) from it, byte for byte as before, and
the evaluator reads item text from L2 and the standard from the linked L1
guideline. Results follow Gemara's terms: an item that needs maintainer
action is `Needs Review`, and only missing technical evidence is
`Unknown`. The decision and the Enforcement Log are built from the
Evaluation Log (L5) and the technical results instead of
`readiness.json`. On the branch, 131 Python tests passed, the result was
33 `Passed` and 1 `Needs Review` for ISO/IEC 5230 and 34 and 1 for
ISO/IEC 18974, the four blockers were unchanged, and the kit example
reported 69 `Needs Review`. [Branch run 47047853278](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47047853278)

## Check results as Gemara logs (M4)

The kit now writes the technical results as an Evaluation Log of a
generated Control Catalog with one control per configured check, and the
outcomes of project-specific hooks as an Evaluation Log of the checklist
catalog, with the project conditions as evidence. The selfcert-pvtr plugin
reads both instead of `technical-results.json` and `project-checks.json`.
On the branch, the three documents passed the pinned CUE validation, 137
Python tests passed, and the plugin matched all 69 results on the sample,
on the kit example and in the three synthetic scenarios.
[Branch run 47065845036](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47065845036)

## Kit repository and wider plugin parity (M4)

The kit moved with its history to
[selfcert-kit](https://github.com/TakashiNinjouji/selfcert-kit), and
`kit/` is now that repository as a submodule pinned to a commit. The
`kit-example` job calls selfcert-kit's reusable workflow at the same
commit, and the copy of the workflow here was removed. CI also compares
the kit's evaluator and the selfcert-pvtr plugin in three synthetic
scenarios on a copy of the repository: reviews 400 days old, a
conformance review older than 18 months, and failed or missing technical
results. All results matched, including 7 `Failed` and 4 `Unknown` items
in the third scenario. In selfcert-pvtr's CI, the plugin also ran from
the Privateer CLI, pvtr v0.24.3, on the kit's minimal example.
[Branch run 47061155962](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47061155962)

## Policy and review logs as plugin inputs (M4)

`kit/export/gemara.py reviews` writes one Gemara Evaluation Log per
reviewer from the review records, which are unchanged. Each `yes` or `no`
is an entry with the reviewed files and their recorded SHA-256 as
evidence. The Policy now states the review age as a parameter of each
assessment plan and references the evidence mapping and `selfcert.json`
as local supplements. The kit run writes `project-checks.json` with the
outcomes of the sample's Q17 and binary review hooks. The
[selfcert-pvtr](https://github.com/TakashiNinjouji/selfcert-pvtr) plugin
reads these documents, runs nine rules per requirement through the
Privateer SDK v1.35.0, and writes one Gemara v1.6.0 Evaluation Log. CI
installs the plugin at a pinned commit and compares its results with the
Python evaluator's. On the branch, the review log and the plugin's log
passed the pinned CUE validation, 136 Python tests passed, and all 69
results matched: 67 `Passed` and 2 `Needs Review` for the sample, 69
`Needs Review` for the kit example. Parity on these two projects covers
few `Failed` or `Unknown` cases; the plugin's unit tests cover them.
[Branch run 47054091514](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/47054091514)

## Signed evaluation of main (M7)

The `attest` job in `ci.yml` runs after `ledger` for `main` pushes and the
schedule. It downloads the run's `compliance-evidence`, signs
`gemara-checklist-evaluation.json`, `readiness.json` and
`selfcert.cdxa.json` with `actions/attest`, and verifies the signatures
against the repository, `.github/workflows/ci.yml`, the predicate type
and `refs/heads/main`. The predicate holds the commit, the run ID,
`declarationStatus` and the coverage counts. Only this job holds
`id-token: write`, `attestations: write` and `actions: read`.

Records of passed evaluations now name the attestation and keep copies of
the three files under `records/<kind>/<record name>/`. The files are
already published in the public `compliance-evidence` artifact and hold
review rationales, logins, paths, digests and results. On `e40e896` they
totalled about 300 KB, or about 24 KB compressed, per record.
`scripts/verify_evidence.py` checks the copies against the record and the
signatures with `gh attestation verify`.
[Verification steps](VERIFY-EVIDENCE.md)

In a manually dispatched run on `699d983`, `evaluate` and `kit-example`
passed, and `attest`, `ledger` and `draft` were skipped as the branch is
not `main`. All 95 Python tests passed, including the record fields, the
stored copies and failures on a changed copy or digest. Records before
this change have no signature.
[Run 46951520967](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46951520967)

On the push of `6f25d6f` to `main` (2026-12-02 19:39 UTC), the `attest`
job signed the three files. The signature was recorded in Rekor, log
index 4219886821, and `gh attestation verify` in the job succeeded. The
`ledger` job stored the record and the copies under
`records/supply/20261202T193927Z-6f25d6f509bb/`. A local run of
`scripts/verify_evidence.py` with the short and the full commit matched
the copies to the record and verified the signatures. Verification by a
third party outside this project's CI is not yet done.
[Run 46954110095](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46954110095) · [Attestation](https://github.com/TakashiNinjouji/selfcert-example/attestations/75386578)

## Supply and monitoring records

`scripts/supply_records.py` builds a public-safe record of digests and
results from each evaluation. On a push to `main` the `ledger` job appends
a supply record to the `evidence` branch, and the six-hour schedule
appends a monitoring record. The job also runs when `evaluate` failed. It
then reads the `ci-diagnostics` artifact instead of `compliance-evidence`.
Each record states the evaluation result and the SHA-256 of `Cargo.lock`
taken from Git. The job holds `contents: write` and never runs for pull
requests. A cancelled run writes no record.

The script only adds new files. The `evidence-ledger` ruleset blocks
deleting the branch and rewriting its history. It does not stop a later
commit from changing or removing an existing record. The `supply` and
`monitor` checks and `scripts/verify_evidence.py` therefore walk the
branch history. Any commit that modifies, deletes or retypes a file under
`records/`, or a merge commit, fails both checks and the verifier. A
shallow history gives `Unknown`. Local tests covered added, modified,
deleted and merged histories and a shallow clone, and the real branch
with 16 commits passed. Besides `ledger`, the `draft` job also holds
`contents: write`.

Two non-gating technical checks read the branch. `supply` requires a
record for the currently supplied `main` revision whose lockfile digest
matches Git and whose evaluation passed. `monitor` requires a passed
monitoring record from the last 24 hours, written by a scheduled run or
by a manual `workflow_dispatch` run with `monitor: true` on `main`.
Records from other events or refs do not count. Both report `Unknown` until
the first records exist, and they do not block merges. A record that
cannot be read or has an unexpected schema or kind fails both checks. Eleven items that previously cited the empty
`releases.json` or `vulnerabilities.json` now combine a review of the
procedures with these checks, so a growing record does not invalidate
reviews. The checklist now has 54 manual and 15 hybrid items. A local
trial against a temporary Git remote created the branch and appended a
failed supply record and a passed monitoring record. `supply` then
failed with the recorded evaluation result, and `monitor` passed. After
an unreadable file was added to the branch, both checks failed and named
it.
[Kit](https://github.com/TakashiNinjouji/selfcert-kit)

## Periodic review date rule (M4)

The ISO/IEC 5230 Q34 date check now uses the ISO/IEC 18974 Q35 rule: the
latest completed review must fall within the 18 calendar months before the
evaluation date. It no longer needs two completed dates, so a first
declaration can pass it with one review. Gaps between earlier reviews are
no longer checked. All 97 local Python tests passed. Both items remain
`Unknown` because `compliance/records/conformance.json` has no completed
review and both answers are `pending`.
[Review date rule](M4-REVIEW-DATES.md#one-rule-for-both-questions)

## CI tool cache (M1)

In run 46899249033 the `evaluate` job took about five minutes. Installing
tools took 274 seconds of that time. Building `cargo-audit` and
`cargo-deny` from source took about 127 and 94 seconds. The technical
evaluation step took 9 seconds.
[Run 46899249033](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46899249033)

The workflow now restores the four Cargo tools from the GitHub Actions
cache. The cache key covers the runner OS, architecture and image,
`rust-toolchain.toml` and `scripts/bootstrap-ci.sh`, which pins the tool
versions. The bootstrap still runs `cargo install --locked` for each
tool. A local test showed that this skips an already installed version,
exits 0 and logs the version. The bootstrap then logs the SHA-256 of
each tool binary in `output/bootstrap.log`. Push events now run only on
`main`, so a pull request runs the workflow once per commit instead of
twice.

Run 46907145345 on PR #29 commit `4497845` measured both cases.

| Attempt | Cache | Install tools | `evaluate` job |
| --- | --- | --- | --- |
| 1 | Not found, about 12 MB saved | 267 s | 5 min 2 s |
| 2 | Hit on the same key | 53 s | 1 min 26 s |

In attempt 2, `cargo install --locked` logged each pinned version as
already installed. The remaining install time was spent on the Rust
toolchain, Python packages, CUE, Gemara and the SPDX files. The SHA-256 of
all four tool binaries matched between the built and the restored copies.
Both attempts passed 72 Python tests and the technical checks.
[Run 46907145345](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46907145345)

## M1 development and CI baseline

The checked-out initial revision `16940cf` already contains Cargo.lock and
pins Rust 1.100.1 for x86-64 GNU. M1 retained both and added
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
evidence manifest verified. These are results from the M1 revision.

## CI after PRs #12–#14

PRs #12–#14 are merged. The push run for `e8463c7` succeeded and GitHub
listed `compliance-evidence` artifact `15574007832` for that commit.
The archive download returned HTTP 403 from this environment.
The run and artifact metadata were verified. No scheduled run was listed
after PR #14. The local `python scripts/monitor_release.py` returned
`NO_TARGET` against the actual repository.
[Push run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46817093364) · [Artifact](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46817093364/artifacts/15574007832)

## CI after PRs #15–#17

PRs #15–#17 merged. The push run for `a311cd3` succeeded. GitHub listed
`compliance-evidence` artifact `15575009289` with that same commit. The
archive download returned HTTP 403 from this environment, so its manifest
could not be checked here. No GitHub schedule run or published release was
listed in the verification window. A local `python scripts/monitor_release.py`
run on `a311cd3` returned `NO_TARGET`.
[Push run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46821460394) · [Artifact](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46821460394/artifacts/15575009289)

## CI after PRs #18 and #19

The main push for `ff1eb68` succeeded and produced
`compliance-evidence` artifact `15578370041` for that commit. Cloud
downloads returned HTTP 403. The browser-downloaded ZIP supplied by the
maintainer matched the GitHub ZIP digest. Its inner manifest SHA-256
was recorded separately. In another Git clone, `python
scripts/replay_q17.py` verified all files and reproduced the CI Q17
machine `PASS` and scanner `NO_FINDINGS`. Wrong commit and manifest
inputs were rejected. The CDXA generated from the CI files passed
`python scripts/export_cdxa.py --check` with the pinned 1.7 schema.
All 53 Python tests passed on this baseline. Signature, workflow
identity and delegation remain unverified.
[CI replay procedure and observations](M7-CI-Q17-REPLAY.md)

No schedule run or published release was listed at verification time.
A local `python scripts/monitor_release.py` returned `NO_TARGET`.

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
SPDX 3.0.1 SHACL validations, both SBOM consistency checks and all 20 Python
tests. Tests cover missing Cargo packages and edges, external link scope and
executable tampering, including a mismatched SHA-512 in a synthetic candidate
archive. On real local build artifacts, removing `serde_json` from the source
graph and changing one byte in a copy of the executable each failed the
corresponding consistency check.

[Main run 46761827360](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360)
passed for merge commit `f0ceae9`, including the Gemara schema and technical
gates. GitHub reports a successful upload of
[`compliance-evidence`](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360/artifacts/15547763930).
The run skipped packaging, candidate verification and the draft release job.

The local executable directly linked `ld-linux-x86-64.so.2`, `libc.so.6`
and `libgcc_s.so.1`. The local distribution inventory collected documentation
for five Cargo dependencies and zero Rust toolchain notices. The installed
toolchain provides `COPYRIGHT-library.html`, which the `LICENSE*` collection
pattern misses. The native and static inputs, actual third-party obligations
and a reviewed candidate archive remain open. [Binary review procedure](BINARY-RELEASE.md)

In the follow-up based on `1037754`, local collection captured two installed
Rust notices, including `COPYRIGHT-library.html`, and the diagnostic map
identified nonzero-sized input sections from 14 Rust archives and native
startup objects. The diagnostic and normal x86-64 GNU executables matched
byte for byte. The 21 Python tests, six technical checks, both SBOM SHACL
and consistency checks, and four Gemara validations passed. Complete static
composition, license selection and actual candidate review remain open.
[M2 distribution evidence](M2-DISTRIBUTION-EVIDENCE.md)

The maintainer worksheet maps the collected Cargo, toolchain and native
evidence to candidate license and notice materials. Component decisions,
unresolved inputs and final candidate review remain pending.
[M2 distribution review worksheet](M2-DISTRIBUTION-REVIEW.md)

Local M2 worksheet follow-up on the `ef4ef78` baseline verified the retained
executable and diagnostic report digests, rechecked 16 inventory file digests
and both native package copyright digests, and reproduced the ELF direct-link
list. A fresh release build matched the retained binary on SHA-256 and SHA-512.
The package command stopped at the pending binary obligations review. Review
of exact native and Rust source attribution, possible incorporated Cargo
code and the actual archive contents remains open.
[Distribution review readiness](M2-DISTRIBUTION-REVIEW.md#evidence-recheck-and-review-readiness)

A clean `0aef363` diagnostic and normal build matched on SHA-256 and SHA-512.
The link map, Rust lockfile and archive member evidence distinguish the
toolchain and Cargo `memchr` 2.8.3 inputs, and expose a 2.8.0 installed
notice entry. Debian source rules and original terms were inspected for
the observed glibc and GCC startup objects. The original evidence run
passed 21 tests. On `35cb409`, 25 Python tests passed and
`python scripts/distribution.py package` again stopped at pending review
(`output/package-gate.log`).
[Static input provenance](M2-STATIC-PROVENANCE.md)

The `e8463c7` distribution worksheet names candidate materials for each
unresolved static input and links them to the observed build. The 38
Python tests passed and `python scripts/distribution.py package` stopped
at the pending review (`output/package-gate.log`). Exact delivery scope,
license selections and approval remain pending.
[Proposed materials](M2-DISTRIBUTION-REVIEW.md#proposed-materials-for-maintainer-review)

The attached CI inventory from `ff1eb68` matched the saved local
inventory at SHA-256
`eb46441f34b1e9b8fd104134c8561358b1e064d2160d904702eb1d7c469a28af`.
All 16 notice and license file digests matched. The recorded CI executable
SHA-256, `f8eae3a517c9971de2a4f8dfc8350dc31142ee1cd004b0f578699b0ababa54ad`,
differs from the local executable used for the diagnostic link map. The
local map's retained-section findings therefore remain scoped to that
binary. For the CI build, resolve the exact retained native sections
and unresolved Cargo implementation code, reconcile the toolchain notice
version, and verify the final delivery inventory before recording a
license selection or approval. The binary review is `pending`.
[M2 candidate materials](M2-DISTRIBUTION-REVIEW.md#proposed-materials-for-maintainer-review)

On `a5635f5` with the CI link evidence change, the local locked normal
and diagnostic builds matched on both hashes and all bytes. Run
`python scripts/run_checks.py` followed by
`python scripts/link_evidence.py --public-report output/link-evidence.json`.
The 57 Python tests, six technical checks and workflow lint passed.
Baseline GitHub push run `46835196980` succeeded. The added step needs
a signed PR run before its CI observations can be used. The review
still needs CI-bound input attribution and exact distribution terms.
[Link summary procedure](M2-DISTRIBUTION-EVIDENCE.md#link-evidence-for-the-ci-build)

## M3 through M8

| Area | Checked or implemented | Open |
| --- | --- | --- |
| M3 SBOM quality | Source and build consistency reports ran in CI. Published Telco 1.2 is selected. The CISA 2026 v2.1 and BSI TR-03183-2 v2.1.0 PDFs and all three verification tables are pinned for review. All profile results are `UNKNOWN`. | Profile validators, operational and delivery evidence, SBOM signature verification, Gemara quality records, OPA gating and replay. |
| M4 Assessment | 69 mapped entries, schema-validated Gemara catalogs and logs, and review-record validation including age and digests. F01–F06 are recorded first-party assertions. | Crosswalk verified 34 and 35 unique section/ordinal/ID matches. Six checklist tests passed. Correspondence: 39 matches, 19 gaps and 11 scope decisions. The two completed review date checks both returned `UNKNOWN` for the empty history. On `35cb409`, 31 local Python tests, six technical checks and checklist CUE validation passed. Replay with `python scripts/assess_checklist.py --as-of 2026-12-02` and inspect `output/readiness.json`. Remaining rules, operational evidence and all 69 human reviews are pending. [Date checks](M4-REVIEW-DATES.md) · [Checklist crosswalk](M4-CHECKLIST-CROSSWALK.md) |
| M5 Security and enforcement | RustSec scan on the checked-out revision, configured six-hour schedule, deadline simulation with synthetic events, and a blocker report. | Released-revision monitoring, actual incident and vulnerability tracking, exception records and corrective-action evidence. |
| M6 Assurance exports | On `a311cd3`, `python scripts/export_cdxa.py` and `--check` validated the local `output/experimental-q17.cdxa.json` against pinned CycloneDX 1.7 and the Q17 source. All 48 Python tests and six technical checks passed. [Replay steps and mapping](M6-CDXA-Q17.md) On `9ae4114`, CI exported and validated all 69 items for the sample and the minimal example. [Kit export](#reusable-kit) | Native mapping of results and answers, SPDX 3.1, signed attestations and synthetic private-policy scenario. Release approval and independent verification are still required for M8. |
| M7 Verification | Local digest manifest and archive verifier, tested locally with fixtures. Each `main` evaluation is signed and verified in CI, first on `6f25d6f`, and a verifier script is provided. [Signed evaluation](#signed-evaluation-of-main-m7) | Independent verification outside CI, signing through the kit workflow from another repository, authenticated standing delegation, signed declaration, independent replay, and trust and recovery cases. |
| M8 Release | Conditional candidate and draft jobs. | Actual candidate review, manual publication approval and all applicable PoC evidence. |

On `35cb409`, `python scripts/monitor_release.py` reported `NO_TARGET` and
saved `output/release-monitor.json`. The 31 Python tests and six technical
checks passed locally. The workflow passed `actionlint`. The scheduled
path and an actual released-revision scan remain unverified.
[Release monitor](M5-RELEASE-MONITOR.md)

The Q17 development RustSec binding check passed locally on `e8463c7`
with `NO_FINDINGS`. The 43 Python tests and all six technical checks
passed. Run `python scripts/run_checks.py` followed by
`python scripts/assess_checklist.py --as-of 2026-12-02` and inspect
`output/development-audit.json` and `output/readiness.json`. All human
answers are still `pending`. Published-revision scans and detection coverage
of supplied software remain open.
[Q17 evidence check](M4-VULNERABILITY-DETECTION.md)

The Q17 replay on `a311cd3` matched the saved machine result in a separate
local Git clone. Run `python scripts/replay_q17.py --help` for the checkout,
evidence and independent manifest digest inputs. The 49 Python tests
passed. Signature, workflow identity and delegation are unverified and
remain M8 prerequisites. [Inputs, replay commands and results](M7-Q17-REPLAY.md)

The provisional crate allowlist is Apache-2.0 and MIT. Native and toolchain
obligations still require review. The CRA-inspired calculator runs simulated
events and sends no reports. The Telco 1.2 draft and published text are
pinned. The published edition is the assessment baseline for SPDX 3.0.1.
The initial validator reports the published Telco 1.2 label. The supplied CISA and BSI PDFs match the
requested editions. Their SHA-256 digests and primary requirement locators
are recorded. Direct publisher downloads returned HTTP 403, so matching
their bytes to the supplied files remains open. [Telco verification table](M3-TELCO-1.2-VERIFICATION.md) · [CISA verification table](M3-CISA-2026-VERIFICATION.md) · [BSI verification table](M3-BSI-2.1.0-VERIFICATION.md)
[Reference and applicability research](M3-PROFILE-BASELINES.md) · [Policy](../POLICY.md) · [Design](HANDOFF.md) · [Findings](FINDINGS.md)

The local M3 starter run on `0aef363` exercised eight checks on each SBOM. It recorded 12
passes, two missing Tool associations and two unknown source hash results.
Both overall results remain `UNKNOWN` for each profile. Identifiers, full
dependency and hash coverage, signatures, operational evidence and actual
delivery remain pending. The follow-up below records the generator link and version. [Initial profile measurements](M3-INITIAL-MEASUREMENTS.md)

On `35cb409`, the generator follow-up passed the two Telco tool checks
on each SBOM and all 26 Python tests. Run `python scripts/run_checks.py`
and `python scripts/sbom_quality.py` to reproduce the result. The observed
reports are `output/sbom-quality.json`, `output/sbom.log` and
`output/binary.log`. The two source executable hash checks and all
profile-wide results remain `UNKNOWN`.
[Generator measurements](M3-INITIAL-MEASUREMENTS.md#generator-linkage-follow-up)

On `e8463c7`, the Cargo identifier and dependency follow-up passed all
12 scoped checks across the two SBOMs and three profiles. The 39 Python
tests, six technical checks and both official SHACL validations passed.
Run `python scripts/run_checks.py` and `python scripts/sbom_quality.py`
and inspect `output/sbom-quality.json`. Coverage outside the resolved
Cargo graph, actual delivery and signatures remain open.
[Cargo profile measurements](M3-INITIAL-MEASUREMENTS.md#cargo-identifier-and-dependency-follow-up)

M8 remains `BLOCKED` / `NOT_DECLARED`. The project still needs a reviewed
distribution inventory and approval, applicable checklist and SBOM
results, completed assurance exports, verified signatures and delegation,
independent verification of signed release evidence, and approval of
the exact release candidate. All 69 human assessments are pending and profile-wide results
remain `UNKNOWN`.
