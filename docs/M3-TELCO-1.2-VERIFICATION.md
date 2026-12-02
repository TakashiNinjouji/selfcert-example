# Telco 1.2 verification plan for SPDX 3.0.1

The maintainer selected the published OpenChain Telco SBOM Guide 1.2 as the
baseline for the current source and build SBOMs. The draft remains available
for historical comparison. This is a verification plan. The profile result
for each SBOM remains `UNKNOWN`. [Reference register](M3-PROFILE-BASELINES.md) ·
[Pinned published guide](https://github.com/OpenChain-Project/Telco-WG/blob/681dbf694bb00eaa8c14984df06771bd637d51dc/OpenChain-Telco-SBOM-Guide_EN.md)

**S** covers the source SBOM, **B** the build SBOM, **D** the actual delivery
and **O** operating evidence. Inspect the two graphs independently and bind
each finding to the SBOM digest and release scope. Current observations come
from the exporter, local CI-compatible evidence and the merged M2 work.
The delivery and operations rows require additional evidence.
[M2 implementation status](IMPLEMENTATION-STATUS.md#m2-build-and-sbom-evidence)

| Published guide locator | Applicable subject and rationale | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| §3.1 SPDX version | S, B. Both are exchanged SPDX documents. | Both declare SPDX 3.0.1 and passed official-model SHACL. | Validate the exact context and declared version with pinned rules. Keep the SHACL result separately. |
| §§3.2, 3.6 author | S, B. Attribute each document's creation. | `CreationInfo.createdBy` points to an Organization. | Verify the referenced party and its identity against the recorded producer of each SBOM. |
| §3.2 author signature | S, B, D. The SPDX 3.0.1 author signature is carried in an external envelope. | Digest manifest and gated attestation steps. | Require an author-signed envelope for each SBOM. Verify exact bytes, signer identity and trust material. Test rejection of swapped subjects and changed bytes. |
| §3.2 data format name and version | S, B. Identify the syntax and model for each graph. | JSON-LD context and `CreationInfo.specVersion`. SPDX is implicit in the 3.0.1 mapping. | Parse and validate both against the pinned context and version. |
| §§3.2, 3.6 generation context | S, B. Specify how each inventory was obtained. | The source graph has `source` type and the build graph has `build` type. | Compare `software_sbomType` with the collection method and artifact evidence. |
| §§3.2, 3.6 generation time | S, B, O. Bind creation time to each generation run. | `CreationInfo.created` and CI timestamps. | Check valid timestamp, chronology and correspondence to the generating run. |
| §§3.2, 3.6 tool name and version | S, B, O. Identify the actual producer of the document. | Both local SBOMs link the actual named exporters through `createdUsing`. | The replay compared the recorded exporter SHA-256 revisions with the actual script files. Verify the exact assessed files and generator identity for a delivered SBOM. |
| §3.2 SBOM version | S, B, O. Identify the exact revision of each published SBOM. | SBOM `spdxId` and build evidence digests. | Use the guide's SBOM ID convention and test revision identity across reruns and changed graphs. Where a revision link is used, verify its direction and target. |
| §§3.2, 3.6 component and software names and versions | S, B. Identify the product and covered components. | Cargo identities, package version properties and the executable root. | Compare root software version and component name/version against Cargo and actual delivery. Resolve or report unavailable external versions. |
| §3.2 component identifiers | S, B for covered packages. | Crates.io PURLs are emitted in `software_packageUrl`. | Track the recommended PURL separately. When present, validate syntax, package identity and property placement. |
| §3.2 component hash value and algorithm | S, B, D for covered packages. Check the actual bytes represented by each hash. | Cargo.lock checksums, file-level SHA-256/SHA-512 for the executable and artifact digests. | Check per-package `verifiedUsing` and `Hash.algorithm`. Bind source checksums to source archives and binary hashes to the stated binary subject. Treat missing package hashes as gaps. |
| §3.2 component producer | S, B for covered packages. | Package sources and registry PURLs. | Corroborate `suppliedBy` or `originatedBy` against attributable upstream evidence. A registry URL alone leaves producer identity open. |
| §3.2 component license | S, B for covered packages. | Declared Cargo license relationships and original texts. | Check meaningful `hasDeclaredLicense` or `hasConcludedLicense` relationships for each package. Record unknowns and verify concluded terms against actual review. |
| §3.2 component dependency relationship | S, B. Check coverage and relationship roles for each package. | Cargo `dependsOn` edges, SBOM structure, distribution file and dynamic-link edges. | Verify at least one qualifying `describes`, `contains` or `dependsOn` relationship per package and confirm direction, scope and transitive coverage. |
| §3.2 legacy download location, copyright and creator comment fields | S, B use SPDX 3.0.1. The guide lists these particular fields for its specified 2.x editions. | Both outputs declare 3.0.1. | Record the basis for excluding the legacy representation checks. Evaluate the 3.0.1 fields required by the guide separately. |
| §§3.3–3.4 machine and human readable formats | S, B as deliverable files. | JSON-LD parse and SHACL results. | Parse the exact delivered JSON-LD and verify it can be inspected as JSON. |
| §3.5 filename | S, B, D as delivered filenames. | Current names end in `.spdx.json`. | Verify a `.json` or `.jsonld` suffix. Report `.spdx3.json` as a separate recommendation. |
| §3.7 delivery timing | D, O for source and binary. | CI artifacts have run timestamps. | Check timestamped recipient delivery evidence for each actual SBOM and matching software version. |
| §3.8 delivery method | D, O for each software package. | The gated binary candidate design embeds the SBOM. | Inspect real deliverables and compare embedded bytes to the assessed SBOM. If embedding is technically infeasible, record the reason and verify 18-month hosting and copying rights. |
| §3.9 encryption, storage and access | D, O for shipped SBOMs. | Public development CI artifacts. | Verify delivery and storage protections for integrity, authenticity and confidentiality. Review key protection, recipient access controls and agreed mechanisms. A public copy leaves this check open. |
| §3.10 coverage and known unknowns | S, B, D. Scope is what the recipient receives. | Locked graph, embedded inventory, ELF links and diagnostic link map. | Reconcile delivered OSS and transitive components, document known unknowns, and examine recommended commercial coverage where applicable. |
| §3.11 SaaS | D, O if scope includes a SaaS offering. | The scoped delivery is source and a GNU executable. | Record out-of-scope rationale and revisit if SaaS enters scope. |
| §3.12 containers | D, O if a container is delivered. | No container in the scoped delivery. | Record out-of-scope rationale. If delivery changes, inspect packages, copied files and build inputs. |
| §3.13 SBOM verification recommendation | S, B, D. This section recommends a signature. | Manifest and gated attestation design. | Report the recommendation separately. §3.2 still requires its author-signature envelope. Confirm whether one verified envelope supplies both forms of evidence. |
| §3.14 merged SBOMs | S, B when a graph is assembled from linked SBOMs. | The exporter generates each graph directly. | Revisit if merging is introduced. Resolve exact linked artifacts, IDs and relationships. |
| §3.15 confidentiality terms | O, D when confidentiality terms affect delivery. | Public illustrative policy. | Review actual terms for limits on republication of SBOM portions associated with software the recipient can redistribute. |
| §4 optional compatibility notice | D if the project makes the assertion. | Current profile results are `UNKNOWN`. | Review notice wording and scope only after obtaining supporting evidence. |

Implement the document-level and package-level checks first with positive and
negative fixtures. Compare the output against the exact generated SBOMs.
Assess signature and delivery separately against real artifacts and records.
Record the input digest, reference revision, applicability rationale and
failing requirement for each result. Leave gaps and unreviewed subjects
explicit. [Implementation status](IMPLEMENTATION-STATUS.md)
