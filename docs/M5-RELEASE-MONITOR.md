# M5 released-revision RustSec monitoring

The scheduled CI step observes the latest published GitHub Release for
this repository. It selects by publication time, including published
prereleases, and excludes drafts. The release tag resolves to a commit via
GitHub's Git references and annotated tag objects. The monitor fetches
`Cargo.lock` at that commit and verifies the returned Git blob ID. It
scans the bytes via standard input without checking out the tag or running
released code. The report records the release ID, tag, publication time,
resolved commit, lockfile SHA-256 and observed RustSec database commit
when available. This covers the first input and scan-result checks for A12.
[Supported release policy](HANDOFF.md#7-security-and-cra-inspired-policy)

| Result | Meaning |
| --- | --- |
| `NO_TARGET` | GitHub returned no published release. |
| `METADATA_ERROR` | Release listing, tag resolution or commit-bound lockfile retrieval failed. |
| `SCAN_ERROR` | The scanner did not provide a usable result. |
| `FINDINGS` | The RustSec report contains vulnerability findings or informational warnings. |
| `NO_FINDINGS` | The scan completed with no reported vulnerabilities or warnings in its Cargo.lock scope. |

The separately scheduled branch of the CI job saves
`output/release-monitor.json` with the other evidence. Metadata and scan
errors return nonzero and preserve that JSON in failure diagnostics.
Observed findings feed review. The existing development audit and
decision gates continue to run separately. This report covers public
RustSec advisories for the observed lockfile. Native dependencies, other
advisory feeds, moved-tag history, finding triage and durable operational
retention remain open.

## Local replay

Run from the repository root with the pinned scanner and GitHub CLI
access to the public repository.

```bash
python -m unittest discover -s tests -v
python scripts/monitor_release.py
jq '{status, target, reason, advisoryDatabaseCommit}' output/release-monitor.json
```

On `35cb409`, GitHub returned no published release. The actual monitor
recorded `NO_TARGET`; the release scan was skipped. A separate scanner smoke
test passed the development lockfile via standard input and returned no
findings at RustSec database commit
`8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`. The six monitor fixture tests
covered paginated listings, draft exclusion, lightweight and annotated
tags, lockfile mismatches, errors, findings and clean scans. All 31 local
Python tests and the six existing technical checks passed. The new
scheduled CI step and an actual released-revision scan still need a
GitHub run with a supported published version.
