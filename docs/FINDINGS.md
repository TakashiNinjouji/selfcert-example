# Experimental findings

These observations describe specific experiments and their evidence. They carry no program conformance or regulatory conclusion. The [roadmap](ROADMAP.md) tracks work, and the [implementation status](IMPLEMENTATION-STATUS.md) records CI and local results.

The first M3 profile checks found an absent Telco tool association in both
SHACL-valid SBOMs. CISA SHA-256 and BSI SHA-512 checks matched the local
executable only. [Initial profile measurements](M3-INITIAL-MEASUREMENTS.md)

The released-revision monitor returned `NO_TARGET` on the actual repository.
An empty release list prevents a released lockfile scan. Fixtures cover
the remaining monitor branches. [Release monitor](M5-RELEASE-MONITOR.md)

## Hypotheses

- Versioned controls and evidence references can make routine checks reproducible and missing evidence visible to reviewers.
- A common evaluation record can support independent assurance exports if each mapping preserves scope, provenance and any differences in meaning.
- An organization may be able to share a verifiable public summary of a private assessment if it defines which inputs and claims an external verifier may inspect.

## Verified observations

| Observation | Supporting evidence |
| --- | --- |
| The initial CI failed in Gemara validation and skipped evidence upload. Locally, CUE 0.14.2 rejected the v0.15.1 language version required by Gemara v1.6.0. The updated workflow passed with CUE 0.15.1. | [Initial run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46730377397), [M1 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46753670909) |
| After the official SPDX model became available, initial source and build SBOMs failed SHACL. The shared exporter corrected the creator reference and the JSON-LD license-expression terms. Both SBOMs then passed official-model validation. | [M1 change](https://github.com/TakashiNinjouji/selfcert-example/pull/1), [Export fixture](../tests/test_export.py), [M1 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46753670909) |
| A local check rejected an actual source SBOM with `serde_json` removed and rejected a copy of the actual executable with one byte changed. The M2 main run passed the real build, SHACL checks and local consistency gate. | [M2 change](https://github.com/TakashiNinjouji/selfcert-example/pull/2), [Consistency checker](../scripts/sbom_quality.py), [M2 main run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360) |
| Building four pinned Cargo tools from source took most of the CI time. With the tools restored from the Actions cache, the `evaluate` job took 1 min 26 s instead of 5 min 2 s, and the tool binaries had the same SHA-256 as the built copies. | [Implementation status](IMPLEMENTATION-STATUS.md#ci-tool-cache-m1), [Run 46907145345](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46907145345) |
| In the examined local M2 build, DT_NEEDED included `ld-linux-x86-64.so.2`, `libc.so.6` and `libgcc_s.so.1`. The build SBOM records them as external links. | [Implementation status](IMPLEMENTATION-STATUS.md#m2-build-and-sbom-evidence), [ELF collector](../scripts/binary.py) |
| The initial collector missed `COPYRIGHT-library.html`. The updated collector captured it and `COPYRIGHT.html`, with installed origins and hashes. The byte-identical diagnostic executable had map evidence of positive-sized sections from members of 14 explicit Rust archives. | [Distribution evidence](M2-DISTRIBUTION-EVIDENCE.md), [Notice collector](../scripts/distribution.py) |

The local SPDX 3.0.1 follow-up linked the actual source and build exporters
as Tool elements. Both SHACL-valid documents passed local tool linkage and
version checks against the scripts' SHA-256 digests.
[Generator measurements](M3-INITIAL-MEASUREMENTS.md#generator-linkage-follow-up)

The Cargo profile follow-up compared registry PURLs and directed dependency
edges in both actual SBOMs. These comparisons establish consistency for the
resolved Cargo graph. The binary inventory still needs coverage evidence
beyond that graph. [Cargo profile measurements](M3-INITIAL-MEASUREMENTS.md#cargo-identifier-and-dependency-follow-up)

## Identified limitations

- GNU ELF direct links and embedded Cargo observations leave the full runtime closure and actual linked static composition unresolved. The license documents collected for a component still require review against its role in distribution.
- A SHACL pass establishes that the data passed the model's constraints. The local checks compare specified claims against build evidence. Telco, CISA and BSI requirements still need separate applicability and content checks.
- Gemara schema validation checks record structure. Program evidence still requires substantive review.
- The digest manifest can detect changed bytes relative to its recorded values. Verifying provenance and authorization requires separate trust and replay checks. The currently tested archive examples are synthetic.
- For an operational record cited by a `yes` answer, the evaluator originally only rejected a file with every field empty, so one filled field satisfied every item that cited the file. The mapping can now name the fields each item requires. Nine of the ten items that cite `operations.json` name a field. No item cites `releases.json` any longer. Items that need supply or monitoring records use the `supply` and `monitor` checks instead.
- The policy applies binary obligations only when a binary is distributed. The mapping now adds `binary-review.json` as evidence only under the `binaryDistributed` condition. Four procedure items cite the binary release procedure instead. The four items that need actual component records rely on the `supply` check, which reports `Unknown` until supply records exist.
- The `evidence-ledger` ruleset blocks deleting the `evidence` branch and rewriting its history. A new commit can still change or remove an existing record. The `supply` and `monitor` checks and the verifier now walk the branch history and fail if any commit modified, deleted or retyped a file under `records/` or merged another history, and they report `Unknown` when the history is shallow. The check detects such a change afterwards but does not prevent it, and it relies on the ruleset to keep earlier commits in place. Both jobs with `contents: write` can push to the branch, and a repository administrator can change the ruleset itself.
- The decision always reports `releaseStatus` as `BLOCKED` and lists the unimplemented trust features as blockers. The packaging step, which requires `READY`, therefore cannot run in the current design.
- The first recorded reviews, dated in the maintainer's local date in Japan, were evaluated as future-dated by a runner still on the previous UTC date. The evaluator now takes today's date in the time zone set in `selfcert.json`.
- The workflow defines a six-hour schedule, but GitHub started no scheduled run of it from its addition on 2026-12-01 until 2026-12-02 at 21:41 UTC. That first run came at an unscheduled minute, about 75 minutes after a merge that changed the workflow file, and wrote and signed a monitoring record. Whether the change re-registered the schedule is not established. [First scheduled run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46976967754)
- The schedule was in the workflow file from the first commit on 2026-12-01, the workflow is `active`, and the cron expression is valid, yet the REST API listed no `schedule` run for the four expected times on 2026-12-02. GitHub documents that scheduled runs can be delayed or dropped under load, but four misses in a row suggest the schedule was not registered. That remains an inference: the repository's Actions settings could not be read from the development environment, and the API shows no registration state. A manual `workflow_dispatch` run with `monitor: true` on `main` now runs the same release observation and writes a monitoring record that names its event. The `monitor` check accepts it in place of a scheduled record, so a passed check no longer shows that the schedule works. Whether a manual run satisfies the documented procedure is a maintainer decision.
- The maintainer allowed manual monitoring runs by adding one sentence to `compliance/PROCEDURES.md`. Because 33 items cite that file as a whole, the change returned all 31 of its `yes` reviews to `Unknown` until they were re-recorded. Digests per file make any change visible, but they cannot tell a one-sentence change in one section from a rewrite, so the cost of a re-review grows with the number of items that cite a file.
- A signature on the evaluation of `main` shows which repository, workflow and commit produced the files and that they are unchanged. It does not show that the maintainer reviews are adequate. Records written before signing, and records of failed evaluations, have no signature. The record is written before signing, so a failed signing leaves a record that names a missing attestation. With no scheduled run since 2026-12-01, signatures on monitoring records cannot be checked yet. [Verification steps](VERIFY-EVIDENCE.md)
- The CDXA signature fields stay empty, and the file is signed by an external in-toto attestation. A tool that reads only the CDXA document therefore sees no signature. The verifier script first accepted only the full commit SHA, so a short hash found no record.
- On a cache hit, CI uses tool binaries built by an earlier run instead of rebuilding them. The cache key binds the runner image, the toolchain and the pinned versions. The bootstrap log records the SHA-256 of each tool binary, but no step compares it with an expected value. Their integrity relies on GitHub's cache scoping, under which a pull request can read `main` caches but cannot write them.

The OpenChain crosswalk found a unique match by ordinal for every question
and recorded 19 wording or evidence gaps and 11 scope decisions.
[Checklist crosswalk](M4-CHECKLIST-CROSSWALK.md)

The Q17 CDXA experiment preserved the human `pending` answer with a
project property and could link hashed evidence using native references.
The experiment leaves attestation and conformance score fields empty.
[CDXA field mapping](M6-CDXA-Q17.md#field-mapping-and-limits)

The full kit export kept every answer and result, but only as BOM-level
properties linked to items by name. CDXA claims carry no properties, and
evidence data has no hash field, so digests sit in the claim's references
and match the evidence by path. A `yes` maps to a claim and a `no` to a
counterclaim, while `pending` and unavailable checks (exit 127) have no
native form. The Evaluation Log is not digested because its assessment
times change on every run. In the same CI run, the sample's `asOf` was
2026-12-03 in `Asia/Tokyo` and the minimal example's was 2026-12-02,
because the template sets no time zone.
[Kit export mapping](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/CDXA.md)

## Gemara reference exports

Generating the Guidance Catalog, Policy and Enforcement Log from the
existing records passed the pinned experimental schemas on the first CI
run, without changing any result. The exports exposed four gaps between
the schemas and this use. Mapping entries name an entry ID with
`reference-id`, while single mappings use `entry-id`. An assessment plan
cannot refer to an evaluation method defined in the same Policy, so the
review method is repeated in all 69 plans. The Policy has no place for
parameters shared by all plans, so the review age limit appears as text.
An enforcement action must cite at least one evaluation result, so a gate
held by a reason outside the evaluation, such as unimplemented
authorization checks, can only cite unrelated entries.
[Feedback drafts](GEMARA-FEEDBACK.md)

The stable Control Catalog and Evaluation Log also fit the selected SBOM
quality rules. Reading the rule list from the checks themselves kept the
catalog in step with them. A profile could not be marked `Passed` from
selected rules, so it stays `Unknown`, and that state has to be explained
in the message. The stable Threat Catalog requires every threat to name
affected capabilities. The threat review has no capability model, so the
export added one, a modelling choice outside the reviewed text. Four of
the six technical checks could be linked to threats that the review
names. The experimental Audit Log fit the verification steps and cites
the stored copies by digest, but it has no field that says whether the
auditor is independent of the audited project, so the description has to
say it.

## Gemara documents as inputs

Making the Guidance Catalog the source of the checklist, and the Control
Catalog the evaluator's input, needed one local file. A Gemara mapping
reference has an identifier, title, version, description and URL, but no
structured digest, so the pinned SHA-256 of each official checklist
appears there only as text and stays structured in `sources.json`. The
Control Catalog carries no standard, so the evaluator finds it through
the guideline that each control links to. Adopting the Gemara result
values separated two causes that the earlier single `Unknown` hid: an
item waiting for a maintainer is now `Needs Review`, and only missing
technical evidence gives `Unknown`. The two completeness affirmations are
`Needs Review`. Because the decision reads the Evaluation Log, it no
longer depends on the local `readiness.json`, which remains as the
detailed record of review issues.

## Policy and review logs as plugin inputs

Writing each maintainer review as a Gemara Evaluation Log entry needed one
log per reviewer, because an entry has no assessor of its own and the log
author is the only actor. The reviewed files fit the assessment evidence,
with the recorded SHA-256 as the digest of a source mapping. The Policy
could carry the review age only by repeating a parameter in all 69 plans.
It could name the technical checks of each question as evaluation methods.
It could not list the evidence files, conditional evidence or record fields,
so the plugin reads them from the evidence mapping, referenced from the
Policy as a local supplement. Sample-specific Python hooks could not run in
the plugin; their outcomes are passed as a Gemara Evaluation Log. With these
inputs the plugin matched the Python evaluator on all 69 items for the
sample and the kit example. The Privateer SDK's aggregation, the most severe
step result stopping at `Failed`, reproduced the Python status rule without
a special case. Synthetic scenarios with stale reviews, an expired
conformance review and failed or missing technical results also matched,
including `Failed` and `Unknown` items. Run from the Privateer CLI, the
SDK logs a warning for every step that does not apply, which buries the
result line among many warnings.

## Check results as Gemara logs

The technical results and the outcomes of project-specific checks are now
Evaluation Logs, so every evaluator input except the evidence mapping and
`selfcert.json` is a Gemara document. Technical checks needed their own
Control Catalog, one control per configured check, because an Evaluation
Log can only evaluate controls of a catalog. A project condition, such as
whether a binary is distributed, decides which evidence a review must
cover; it has no place in a Policy and is recorded as `Condition`
evidence of the project check entries. An evidence hook applies to every
item that requires the hooked file, so it is recorded per item.

## Two-tier supply policy

The draft treats each merge to `main` as a supply event, which depends
on checks before the merge. On 2026-12-02 JST, the GitHub API reported
`main-supply-gate` as active on the default branch with no bypass actors.
It requires a pull request and an up-to-date passing `evaluate` check.
It requires zero approving reviews. The API also reported private
vulnerability reporting as enabled. These are repository settings.
The pipeline has no collector for them, and the setting alone supplies
no reporting or response history.
On 2026-12-03 JST, the API also reported `evidence-ledger` as active on
`refs/heads/evidence` with no bypass actors. It blocks deletion and
non-fast-forward updates only.
[Ruleset](https://api.github.com/repos/TakashiNinjouji/selfcert-example/rulesets/28547585) · [Evidence ruleset](https://api.github.com/repos/TakashiNinjouji/selfcert-example/rulesets/28578486) · [Effective branch rules](https://api.github.com/repos/TakashiNinjouji/selfcert-example/rules/branches/main) · [Private reporting setting](https://api.github.com/repos/TakashiNinjouji/selfcert-example/private-vulnerability-reporting)

The evaluators do not read `support` or `reviewMonths` in
`policies/automation.json`. The workflow defines its schedule in YAML,
and the release observer selects the latest published release.
The technical gate does not yet enforce durable records for every
supply event or halt supply based on resource availability. The
maintainer's resource review is a first-party assessment.
[Workflow](../.github/workflows/ci.yml) · [Procedures](../compliance/PROCEDURES.md)

## Open research questions

- Reviews bind to file digests, but supply records grow with every merge, so a review that cites a growing record is invalidated by the next merge. The sample now reviews the procedure and checks record coverage and freshness by machine. How well does this split preserve the meaning of the checklist questions that ask for actual records?

- The published Telco 1.2 baseline adds SPDX 3.0.1 to the earlier draft's SPDX 2.2 and 2.3 scope. Can one author-signed envelope satisfy the mandatory §3.2 requirement and supply the evidence for the §3.13 recommendation? [Telco verification table](M3-TELCO-1.2-VERIFICATION.md)
- CISA's hash element refers to executable artifact bytes. BSI's deployable SHA-512 field depends on file and delivery scope. Which observed artifacts can be bound to both expectations, and where must the result record missing evidence or an applicability condition? [CISA verification table](M3-CISA-2026-VERIFICATION.md) · [BSI verification table](M3-BSI-2.1.0-VERIFICATION.md)
- The Rust 1.100.1 library lockfile and the observed toolchain `memchr` member path name 2.8.3, while the installed library notice names 2.8.0. Which version-matched notices and additional materials should accompany the actual candidate? [Static input provenance](M2-STATIC-PROVENANCE.md)
- Which SBOM guideline requirements can be determined from SPDX data, which require additional operational evidence, and how should ambiguous requirements be represented?
- How much of the canonical assessment record maps to CycloneDX 1.7 declarations and SPDX 3.1 RC1 terms without losing information about scope, applicability or the assessor's decision?
- What evidence can safely be published when policies or review records are private? Which parts of the evaluation could a recipient replay from the public evidence alone?
- How can the first reviewed candidate be evaluated without relaxing distribution, authorization or publication conditions?

## Completed review timing

Timed fixtures confirmed that one recent date can support the ISO/IEC 18974
recency check while the ISO/IEC 5230 cadence check still needs history.
Both checks returned `UNKNOWN` on the real empty history.
[Review date experiment](M4-REVIEW-DATES.md)

The 5230 cadence check could never pass on a first declaration, because it
needed two completed reviews. The verification material of both standards
asks only for an affirmation within the past 18 months, and no OpenChain
guidance on first declarations was found. The 5230 check now uses the 18974
rule, so the evaluator no longer observes whether reviews recur.

## Development RustSec evidence

The Q17 evaluator matched the local scanner output to the development
commit, lockfile and advisory DB. A synthetic finding still yielded usable
scan evidence. The human decision and coverage of supplied software
require separate evidence. [Q17 scan evidence](M4-VULNERABILITY-DETECTION.md)

## Q17 replay boundary

The stored scan was sufficient for a separate checkout to reproduce the
Q17 machine result without a fresh advisory database. The independent
commit and manifest digest inputs support an integrity check. Validating
the producer's identity requires signed provenance.
[Q17 replay](M7-Q17-REPLAY.md)

The browser-downloaded ZIP for the `ff1eb68` push matched the GitHub
archive digest after direct cloud downloads returned HTTP 403. A
separate checkout reproduced the CI Q17 machine result. The CI and
local distribution inventories matched even though the recorded
executable hashes differed. [CI replay observations](M7-CI-Q17-REPLAY.md)

A path-free local link report identified the focused Cargo and toolchain
archive arguments, retained section families and native inputs without
publishing raw linker commands. GitHub runner reproduction remains open.
[Link summary observations](M2-DISTRIBUTION-EVIDENCE.md#link-evidence-for-the-ci-build)
