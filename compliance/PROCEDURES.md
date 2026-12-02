# Program procedures (proposed; adoption and operation require maintainer review)

These procedures implement [POLICY.md](../POLICY.md). Operating parameters are
in [automation.json](../policies/automation.json). A supply event is a merge
to `main` or the publication of a release.

## Scope, roles and review
Maintain the participant register before assignment. Record each person's competence, policy awareness, objectives, expected duties, consequences, and available time, tools and funding. Reassess on changes and at every program review. Announce each policy change in its pull request and record participant re-acknowledgement of the new version. Review the scope before changing supply forms, targets or supported versions. Record process reviews, metrics and improvements in operations.json. Measure outstanding findings, time to triage, completed reviews and technical gate failures per review period.

## Distribution and license obligations
Before each supply event, inspect Cargo.lock and the actual upstream source and license texts of changed components. Record chosen license alternatives, restrictions, rights, notices, changes, integration implications and approvals per component. Archive the source and component inventory for each supply event. Review any vendored or modified source and preserve original attribution and required change notices. Reject incompatible combinations. For source supply, include applicable license texts, copyright and required notices; for a release binary, review every applicable obligation including source offers or accompanying source where required. Do not supply until obligations are met. Deliver required artifacts with the release, verify retrieval, and retain copies for the period in the policy. CI logs alone are not the archive.

## Inquiries, remediation and upstream
Public license inquiries: GitHub Issues. Check the channel regularly and record test results and responses. Assign the maintainer to assess, escalate, correct or withdraw, communicate and close. For legal matters use the bar association in the maintainer's residence when needed; verify suitable expertise or obtain referral. For upstream contributions review rights, license, security and confidentiality, submit upstream under its rules and retain PR or exception rationale. Record participant awareness of contribution policy.

## Security lifecycle
Enable and periodically test private vulnerability reporting, and record the handling of each report and any expertise escalation. Before each supply event, review threats and residual risks, run repeated tests and known vulnerability scans, and record the advisory database revision and results. Record awareness time, affected versions, severity, exploitation, findings, affected components, treatment, owner, evidence, due date, notification and rationale, including no-action decisions. Record zero findings separately from absent scan records. Record each accepted risk with its rationale, scope and expiry. Do not supply while risks are untreated or approval is absent. Scan the `main` head and the latest release at the monitoring interval; retain results and update the support list. Verify fixes and notify users by advisories or release notes as warranted. Export SBOM and relevant risk information in JSON or advisories; review redactions and avoid disclosing private reports.

## Conformance
Review both official checklists at least every 12 months. Keep dated reviews and separate explicit affirmations. Review every assessment and its evidence; a template or passing CI is not sufficient. Do not declare while any answer is pending, negative, stale or unsupported.
