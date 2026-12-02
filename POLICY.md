# Open source license compliance and security assurance policy

Version 1.0. This version takes effect when the maintainer records its adoption in the reviews of OC-5230-01 and OC-18974-01 in compliance/records/assessments.json.

The policy documents are this file and [SECURITY.md](SECURITY.md). See the
[program procedures](compliance/PROCEDURES.md) for implementation.

<a id="POL-PURPOSE"></a>

## Purpose and objectives

To contribute to the sustainable development of the open source ecosystem, the project respects open source license compliance and security assurance and develops and distributes its software transparently.

- **O1** Supply software only after its license obligations are met.
- **O2** Supply software only after known vulnerabilities are triaged and treated within the policy targets.
- **O3** Publish the policy, assessment results and public-safe evidence so third parties can verify them.

<a id="POL-SCOPE"></a>

## Supplied software

- Each merge to `main` supplies a source revision. Support covers the current head.
- Published GitHub releases supply source archives and, when approved, a distribution archive containing the `x86_64-unknown-linux-gnu` executable. Support covers the latest published release, and [binary distribution obligations](docs/BINARY-RELEASE.md) apply when a binary is distributed.

Other branches, pull requests, superseded main revisions, draft releases,
ordinary CI artifacts and other targets fall outside this program's supply
scope. Review and record any change to that scope.

<a id="POL-ROLES"></a>

## Program roles

The maintainer is accountable for the program and currently holds all its
roles. Participants are people assigned a program role, and other
contributors follow the [contribution guide](CONTRIBUTING.md).

<a id="POL-AWARENESS"></a>

## Awareness

Participants confirm their understanding of the policy, objectives, roles,
expected contributions and consequences before taking a role and after each
policy revision. Propose policy changes through a pull request.

<a id="POL-CONSEQUENCES"></a>

## Consequences and corrective action

Stop an affected merge or release and withhold or withdraw the declaration
when program conditions are unmet. Correct or withdraw affected supplied
software, notify users when warranted, and record deviations, exceptions
and corrective actions.

<a id="POL-LICENSE"></a>

## License obligations

Meet applicable license obligations before supplying software. Consult the
[preapproved crate license candidates](policies/automation.json), review
other terms before supply, and exclude incompatible combinations.

<a id="POL-CONTRIBUTION"></a>

## Upstream contributions

Prefer upstream fixes for this project, follow the upstream license and
contribution rules, protect confidential information, and report undisclosed
vulnerabilities through the upstream security channel. Record the upstream
link or the reason for retaining a change locally.

<a id="POL-SECURITY"></a>

## Security assurance

Monitor the sources in the [procedures](compliance/PROCEDURES.md) and notify
users when supported software is affected and they need to act. Only the
maintainer may accept risk, with the scope, rationale and expiry recorded.
Response targets describe operating objectives.

<a id="POL-INQUIRIES"></a>

## Inquiries

Use the [public issue tracker](https://github.com/TakashiNinjouji/selfcert-example/issues)
for license inquiries and the [private reporting channel](SECURITY.md#reporting-and-disclosure)
for known or newly discovered vulnerabilities.

<a id="POL-RECORDS"></a>

## Records and retention

Keep durable evidence for each supply event and retain it for the period
defined in the procedures, measured from the last supply. A `main`
revision's last supply is when the next revision replaces it.

<a id="POL-REVIEW"></a>

## Review and resources

Review the program on the schedule in the procedures and after material
changes, using the measures defined there. At each review, the maintainer
checks whether time, tools and funding are adequate and seeks legal or
security expertise as needed. Suspend supply if a resource shortfall or
maintainer absence prevents the required work, and notify users when warranted.
