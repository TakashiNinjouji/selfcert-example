# Open source license compliance and security assurance policy

Version 1.0. This version takes effect when the maintainer records its
adoption in the reviews of `OC-5230-01` and `OC-18974-01` in
[assessments](compliance/records/assessments.json). This is a personal
project, not an employer program. [SECURITY.md](SECURITY.md) forms part of
the security assurance policy. Operating parameters are set in
[automation.json](policies/automation.json) and procedures in
[PROCEDURES.md](compliance/PROCEDURES.md).

<a id="POL-PURPOSE"></a>
## Purpose and objectives

To contribute to the sustainable development of the open source ecosystem,
the project respects open source license compliance and security assurance
and develops and distributes its software transparently.

- **O1 License compliance.** Supply software only after its license
  obligations are met.
- **O2 Security assurance.** Supply software only after known
  vulnerabilities are triaged and treated within the policy targets.
- **O3 Transparency.** Publish the policy, assessment results and public-safe
  evidence so third parties can verify them.

<a id="POL-SCOPE"></a>
## Scope and limits

The program covers the selfcert-example project at
`github.com/TakashiNinjouji/selfcert-example`. Supplied software has two tiers:

- **Continuous source supply.** The head of the `main` branch. Each merge to
  `main` is a supply event. Only the current head is supported.
- **Releases.** Published GitHub releases with their source archive and, when
  approved, the `x86_64-unknown-linux-gnu` executable. Binary obligations
  apply only when a binary is attached. Only the latest release is supported.

Other branches, pull requests, superseded commits, draft releases, CI
artifacts and other targets are not supplied software. Changes to supply
forms, targets, support or participants trigger a scope review, and the
decision is recorded.

<a id="POL-ROLES"></a>
## Roles and participants

The maintainer, Takashi Ninjouji (@TakashiNinjouji), holds all program roles
and is accountable for license compliance, security assurance, inquiries,
records, risk decisions, release approval and conformance. Program
participants are persons assigned a program role; currently only the
maintainer. Contributors without a program role follow
[CONTRIBUTING.md](CONTRIBUTING.md). Before assigning a role, the maintainer
records the role, required competence, assessed competence and available
time, tools and funding in the participant register. If competence or
resources are inadequate, supply stops until assistance is obtained.

<a id="POL-AWARENESS"></a>
## Communication and awareness

This policy is published in the repository. Each participant acknowledges
this policy and its location, the objectives, the expected contributions
and the consequences before taking a role and after each new policy version.
Policy changes are made by pull request. Expected contributions are to
perform assigned duties under the procedures, keep evidence and report
deviations.

<a id="POL-CONSEQUENCES"></a>
## Consequences of not following the program

Failure to follow the program blocks the affected merge or release, and the
self-certification declaration is not issued or is withdrawn. Affected
supplied software is corrected or withdrawn, and users are notified when
warranted. Each deviation and its corrective action are recorded. There are
no silent exceptions.

<a id="POL-LICENSE"></a>
## License compliance

Project code is licensed under Apache-2.0. Third-party components must be
compatible with distribution of the project under Apache-2.0 in their actual
use. Licenses outside the preapproved list, exceptions and unknown terms
require review before supply. For OR expressions, choose and record an allowed
alternative. For AND expressions, meet every obligation. Review actual license
texts, notices, rights, restrictions and modifications; metadata alone is
insufficient. Record the components and license decisions for each supply
event. Preserve upstream notices and license texts, document modifications
and provide the required source or other materials with each release. Never
supply incompatible combinations or software with unmet obligations. When
needed, obtain legal advice through the consultation service of the bar
association for the maintainer's place of residence, after confirming relevant
expertise or obtaining a referral.

<a id="POL-CONTRIBUTION"></a>
## Contributions to other open source projects

This section governs contributions to other open source projects made for
this project, such as fixes to its dependencies. Upstream fixes are preferred
to local modifications. Contributions must be the contributor's own work or
properly licensed, follow the upstream license and contribution rules, and
contain no confidential information. Undisclosed vulnerabilities are reported
through the upstream security process. Record the upstream link, or the
rationale when a local change is kept instead.

<a id="POL-SECURITY"></a>
## Security assurance

Identify structural and technical threats to the supplied software and its
build and release process, and review them on material change. Before each
supply event, run the tests and known vulnerability checks, and supply only
when the identified risks are treated. Monitor supported supplied software for
newly published known vulnerabilities in the RustSec advisory database and in
private reports. Triage and remediate within the policy targets. These
targets are not guaranteed service levels. Record each finding with its
decision, including decisions that no action is needed. Only the maintainer
may accept a risk, with a recorded rationale, scope and expiry. Notify users
through a security advisory or release notes when supported supplied software
is affected and user action is warranted. Share SBOMs and risk information
with third parties as appropriate, without disclosing confidential reports.

<a id="POL-INQUIRIES"></a>
## Inquiries and remediation

License inquiries are received through public GitHub Issues. Known and newly
discovered vulnerability inquiries are received through private vulnerability
reporting as described in [SECURITY.md](SECURITY.md). For each inquiry,
acknowledge it within the target, assess it, obtain legal or security
expertise as needed, correct or withdraw affected software, inform the
reporter and record closure.

<a id="POL-RECORDS"></a>
## Records and retention

Keep durable records for each supply event: revision, Cargo.lock, component
records, license decisions, notices, SBOMs, scan results, approvals and risk
decisions. CI artifacts alone are not durable records. Retain records for at
least three years after the supplied software was last offered, or longer if
a license requires. For `main`, a revision is last offered when it is
superseded. Keep sensitive evidence private.

<a id="POL-REVIEW"></a>
## Review and conformance

Measure the program metrics defined in the procedures. Review this policy,
the procedures and program conformance at least every 12 months and after
material changes. Assess both official OpenChain checklists listed in
[SOURCES.md](compliance/SOURCES.md), and record each review and the resulting
improvements. Self-certification requires evidence for every applicable
requirement and valid maintainer authorization. Release publication remains
manually approved. CI results do not constitute third-party certification,
and no employer endorsement is implied.
