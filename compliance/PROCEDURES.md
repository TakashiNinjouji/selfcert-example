# Program procedures

These procedures support the [policy](../POLICY.md). The maintainer
records adoption separately and confirms how the pre-supply checks and
durable evidence will operate before putting the policy into effect.

## Supply events

1. **Before a merge or publication.** The maintainer identifies the candidate
   revision and scope, reviews license obligations and security treatment,
   checks the technical results against the candidate, and confirms the
   program has the resources to supply it. Apply the [binary release
   procedure](../docs/BINARY-RELEASE.md) when shipping a binary.
2. **Stop and resume.** Leave the affected pull request unmerged or release
   unpublished if checks fail, required evidence or approvals are missing,
   or the maintainer cannot perform the checks. Record the reason and any
   correction, notify users when warranted, and recheck the candidate before
   resuming. A risk decision does not override existing technical or
   publication gates.
3. **Record the supply.** Link the pre-supply decision to the exact supplied
   commit and, for an attached archive, its digest. In durable storage retain
   dates, the PR or release reference, the lockfile and inventory, license
   selections and deliverables, SBOMs, scan results and risk or approval
   decisions. Keep these records in three layers. Workflow artifacts are
   expiring working copies for review. The `evidence` branch is the durable
   public record: the workflow appends a record for each supply event with
   the commit and the digests of the lockfile, SBOMs, scan results and
   evaluation log, and the branch accepts additions only. Each published
   release attaches the records for its commit and its compliance
   artifacts, and their digests are appended to the `evidence` branch.
   Keep confidential records in restricted storage and refer to them only
   by digest. Retain the underlying evidence for at least three years
   after last supply, or longer if required by applicable obligations.

## License and upstream checks

Inspect the locked dependencies and original terms against the actual use
and delivery scope. Record the chosen alternative for an OR expression and
fulfil every applicable term in an AND expression. Review exceptions,
copyright, notices, changes and source obligations. Preserve upstream
attribution, provide required original notices, license texts and source
materials, and verify recipients can retrieve them. Review source and binary
deliverables for their respective obligations.

For changes intended for an upstream project, check rights and confidentiality
before submitting under the upstream rules. Keep the upstream link or the
reason for retaining the change locally.

## Security and inquiries

Before supply, review relevant threats, RustSec results and private reports.
Monitor the current `main` through change checks and the latest published
release through the [scheduled workflow](../.github/workflows/ci.yml).
The workflow defines a six-hour schedule in YAML.
If the schedule does not run, the maintainer may run the same workflow by
hand on `main` with `monitor: true`. Such a run is recorded with its own
event name and counts as monitoring for 24 hours.
Record the checked revision, advisory database revision and outcome.
Distinguish zero findings from a missing or failed scan.

Triage and track affected components, severity, evidence, dates, ownership,
treatment and closure. Use the [project's response targets](../policies/automation.json).
Record the date, scope, rationale, expiry and outcome of any maintainer risk
decision, and check fixes before closing findings. Share public-safe SBOM and
risk information, and notify affected users by advisory or release note when
action is needed.

Check and test the public issue tracker for license inquiries and the private
vulnerability reporting channel. Acknowledge inquiries within seven days
as an operating target. Record receipt, assessment, escalation,
communication and closure without exposing sensitive details.

## Roles, resources and review

Maintain dated records of role assignments, required competence and its
assessment, and policy awareness before assignment. Review the program and
scope at least every 12 months and after material changes. Record the date and
outcome of each participant's renewed awareness after a policy revision.

At each review the maintainer records the date and result of their own
assessment of time, tools and funding. Record the available routes to legal
and security expertise with the date and outcome of each confirmation.
When needed, seek legal consultation from the bar association serving the
maintainer's residence and seek external security assistance. Check that
the expertise fits the need and record actual use separately from access.
See [checklist correspondence](../docs/M4-CHECKLIST-CROSSWALK.md) for
`OC-5230-15`–`17` and `OC-18974-26`–`28`.

Track outstanding findings, time to triage, completed reviews and technical
gate failures in the operations record. Preserve the separate
[18-month checklist date checks](../docs/M4-REVIEW-DATES.md) and dated
conformance reviews. Record any formal affirmation separately, and withhold
declaration while applicable evidence is pending, stale or unsupported or
an applicable requirement has failed.
