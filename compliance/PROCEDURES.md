# Program procedures (proposed; adoption and operation require maintainer review)

## Scope, roles and review
Maintain the participant register before assignment. Record each person's competence, policy awareness, objectives, expected duties, consequences, and available resources. Reassess on changes and annually. Review the scope before changing distribution or supported versions. Record process reviews, metrics and improvements in operations.json. Measure outstanding findings, time to triage, completed reviews and technical gate failures per review period.

## Distribution and license obligations
For each supplied revision, inspect Cargo.lock and actual upstream source and license texts. Record chosen license alternatives, restrictions, rights, notices, changes, integration implications and approvals per component. Archive the source and component inventory for the supported lifecycle. Review any vendored or modified source and preserve original attribution and required change notices. Reject incompatible combinations. For source distribution, include applicable license texts, copyright and required notices; for binary distribution, review every applicable obligation including source offers or accompanying source where required. Do not distribute until obligations are met. Deliver required artifacts with the distribution, verify retrieval, and retain copies at least three years after last offer or longer if required by licenses. CI logs alone are not the archive.

## Inquiries, remediation and upstream
Public license inquiries: GitHub Issues. Check the channel regularly and record test results and responses. Assign the maintainer to assess, escalate, correct or withdraw, communicate and close. For legal matters use the bar association in the maintainer's residence when needed; verify suitable expertise or obtain referral. For upstream contributions review rights, license, security and confidentiality, submit upstream under its rules and retain PR or exception rationale. Record participant awareness of contribution policy.

## Security lifecycle
Before supply, review threats and residual risks, run repeated tests and known vulnerability scans, record database revision and results for each supported source revision. Record findings, affected components, treatment, owner, evidence, due date and rationale even for no-action decisions. Record zero findings separately from absent scan records. Do not release while risks are unresolved or approval is absent. Scan every supported revision weekly; retain results and update support list. Verify fixes and notify users by advisories or release notes as warranted. Export SBOM and relevant risk information in JSON or advisories; review redactions and avoid disclosing private reports. Test and monitor the private reporting channel; record handling and expertise escalation. See SECURITY.md.

## Conformance
Review both official checklists at least annually and within 18 months. Keep dated reviews and separate explicit affirmations. Review every assessment and its evidence; a template or passing CI is not sufficient. Do not declare while any answer is pending, negative, stale or unsupported.
