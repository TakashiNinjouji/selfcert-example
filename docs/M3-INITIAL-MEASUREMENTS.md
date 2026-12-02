# M3 initial SBOM profile measurements

The source and binary SPDX 3.0.1 SBOMs were generated locally from the
`0aef363` baseline with the pinned Cargo.lock and Rust 1.100.1 targeting
`x86_64-unknown-linux-gnu`. The profile report stores the source and binary
rule results separately under `profiles.*.checks` in
`output/sbom-quality.json`. A rule result applies to the specific field or
artifact in the table. Overall source and binary results for each profile
remain `UNKNOWN` and the quality gate is `NOT_READY`.

| Baseline and locator | Measured field or subject | Source | Binary | Evidence and limit |
| --- | --- | --- | --- | --- |
| Telco 1.2 §§3.1–3.2 | SPDX version | PASS | PASS | Exact SPDX 3.0.1 context and linked creation version. |
| Telco 1.2 §3.5 | Local SBOM filename suffix | PASS | PASS | Both local filenames end in `.json`. Delivered filenames and the naming recommendation remain open. |
| Telco 1.2 §§3.2, 3.6 | Tool-name link | FAIL | FAIL | A named Tool exists in each graph. The document's CreationInfo has no `createdUsing` link. Tool version and reproducibility remain open. |
| CISA 2026 v2.1 p. 9 | Declared format version | PASS | PASS | Pinned SPDX context and version. Deprecation and downstream ingestion remain to be assessed. |
| CISA 2026 v2.1 p. 9 | Generation-context field | PASS | PASS | The SBOM type matches the expected `source` or `build` collection path. Collection granularity remains open. |
| CISA 2026 v2.1 p. 11 | SHA-256 of the primary executable | UNKNOWN | PASS | The local binary root file hash matched recomputed bytes. The source report had no executable subject. Other executable subjects and algorithm naming remain open. |
| BSI TR-03183-2 v2.1.0 §4 | SPDX format declaration | PASS | PASS | The graph declares SPDX 3.0.1. Official SHACL also passed separately. Transition and delivery conditions remain open. |
| BSI TR-03183-2 v2.1.0 §5.2.2, Table 3 | SHA-512 of the primary deployable file | UNKNOWN | PASS | The local binary root file hash matched recomputed bytes. Source deployable and release archive subjects remain open. |

The exact local executable SHA-256 was
`e102b23a8a4641093a321ae374a005897e227faca3d7ef18a317c3abff46ee02`.
The SHA-512 is recorded in `output/binary-info.json`. Both digests matched
the previous local build. The exact SBOM files evaluated in this run were:

| Local file | SHA-256 |
| --- | --- |
| `output/sbom-source.spdx.json` | `fa224a9cc3e5d297efc6df617eb9ac3a39f0a46d65a306222160b39aca1d73c1` |
| `output/sbom-binary.spdx.json` | `c21323a8247f987304ab9448b91b49c9de3ef5b02fbe3063a7649c1065cf6961` |

The SBOM exports include generation timestamps. In a follow-up change,
record a resolvable `CreationInfo.createdUsing` link and a real exporter
version, then rerun the Telco checks.
Identifiers, full dependency and hash coverage, signature, actual
distribution and operational evidence still need assessment. The pinned
verification tables retain the full planned checks.
[Published Telco verification](M3-TELCO-1.2-VERIFICATION.md) · [CISA verification](M3-CISA-2026-VERIFICATION.md) · [BSI verification](M3-BSI-2.1.0-VERIFICATION.md)

## Local replay

Run from the repository root with the pinned tools and SPDX model installed.

```bash
python -m unittest discover -s tests -v
python scripts/run_checks.py
jq -e 'length == 6 and all(.[]; .exit == 0)' output/technical-results.json
python scripts/sbom_quality.py
jq '.localConsistency, .profiles, .qualityGate' output/sbom-quality.json
```

The local run passed 25 Python tests, including four profile tests for
correct, missing and mismatched evidence. All six technical checks passed,
including the real release build and official SHACL for both SBOMs. The
consistency checks passed for both. Changing one byte in a copy of the
actual executable caused both profile digest checks to fail. The profile findings are recorded
independently of the consistency exit code.

## Generator linkage follow-up

The follow-up on `35cb409` links the document's
`CreationInfo.createdUsing` to SPDX Core `Tool` elements. The source graph
links the Cargo metadata exporter (`scripts/export.py`). The build graph links
that exporter and the ELF build exporter (`scripts/binary.py`). SPDX 3.0.1
`Tool` inherits `name` and `verifiedUsing` from `Element`. The project
records the SHA-256 of the actual exporter script bytes as its revision,
using `verifiedUsing` with a `Hash` integrity method. The local version
check compares the names and revisions of all linked tools to the files
used for the replay. The digest is a project convention for the version
identified by Telco §§3.2 and 3.6.
[SPDX 3.0.1 Tool](https://spdx.github.io/spdx-spec/v3.0.1/model/Core/Classes/Tool/) · [Published Telco verification](M3-TELCO-1.2-VERIFICATION.md)

| Local tool check | Baseline source | Baseline binary | Updated source | Updated binary |
| --- | --- | --- | --- | --- |
| Link to named Tool | FAIL | FAIL | PASS | PASS |
| Exporter revision matches local script | Unchecked | Unchecked | PASS | PASS |

The pinned x86-64 GNU release build, official SHACL on both SBOMs, six
technical checks and 26 Python tests passed. The tests reject a missing
or unresolved tool reference and an absent or mismatched script revision.
The report recorded 16 rule passes and two unknown source executable
hashes. Author and SBOM signatures, delivery, operational evidence and
all profile-wide results remain `UNKNOWN`. The quality gate is
`NOT_READY`.

Use the same [local replay commands](#local-replay). To compare the actual
script revisions with the values in the Tool nodes, also run:

```bash
sha256sum scripts/export.py scripts/binary.py
jq '.["@graph"][] | select(.type == "CreationInfo" or .type == "Tool")' \
   output/sbom-source.spdx.json output/sbom-binary.spdx.json
jq '.profiles["Telco-1.2"].checks' output/sbom-quality.json
```

## Cargo identifier and dependency follow-up

The local consistency report already checks package identities, PURLs,
direct dependency edges, relationship endpoints and the lockfile.
The profile rules now reuse those checks to record two separately scoped
outcomes for each SBOM and each pinned profile. They compare
`software_packageUrl` against the expected crates.io PURL for each
resolved registry package, and compare directed Cargo `dependsOn` edges
with the lock-bound Cargo metadata. They require unique graph IDs and
resolvable dependency endpoints. The PURL rule concerns the project's
resolved crates.io packages. Telco recommends PURLs and prescribes the
SPDX property when they are present. The same rule supplies partial
identifier evidence for CISA and BSI.

| Baseline | Identifier and dependency references | Source | Binary |
| --- | --- | --- | --- |
| Telco 1.2 | §3.2, component identifiers and component dependency relationship | PASS / PASS | PASS / PASS |
| CISA 2026 v2.1 | p. 12, Component Identifiers and p. 11, Component Dependency Relationship | PASS / PASS | PASS / PASS |
| BSI TR-03183-2 v2.1.0 | §5.2.4 Table 5, other identifiers and §5.2.2 Table 3, dependencies | PASS / PASS | PASS / PASS |

The source resolution on `e8463c7` had 11 registry packages and 16 direct
edges. The target resolution had five registry packages and five direct
edges. The rule coverage is the Cargo-resolved context. Rust toolchain
and ELF components, actual binary composition, other identifier schemes,
non-Cargo dependency edges, and dependency completeness for the delivered
artifact require additional evidence.

Using the pinned Rust toolchain and Cargo.lock, the local build and both
official SPDX 3.0.1 SHACL checks passed. All 39 Python tests and six
technical checks passed. The fixture tests exercise both export kinds,
including missing and mismatched PURLs, missing and reversed edges and
an unbound lockfile. The 12 new rule results passed. The report contains
28 rule passes and two unknown source executable hashes in total.
Signatures, delivery, operational evidence and all profile-wide results
remain `UNKNOWN`.

Use the [local replay commands](#local-replay) and inspect
`profiles.*.checks.*.registryCargoPurls` and
`profiles.*.checks.*.resolvedCargoDependencies` in
`output/sbom-quality.json`.
