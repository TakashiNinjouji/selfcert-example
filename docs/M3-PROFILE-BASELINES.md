# M3 profile references and applicability

Reference check: 2026-12-02 JST. All three profile results remain `UNKNOWN` for both SPDX 3.0.1 documents. The checks below are proposed. Official-model SHACL and local consistency passes are existing evidence. [M2 CI evidence](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360)

## Reference register

| Material | Version and publication status | Retrieval and immutable reference |
| --- | --- | --- |
| OpenChain Telco SBOM Guide | Requested public English 1.2 draft | Retrieved at `29f140ebba8076e4b85a5320620397b64aa24754`. SHA-256 `3098927bb19a80e97a0fc6a115dafdc5fc2d8915008b41f86fe182d5995c9fb2`. [Pinned draft](https://github.com/OpenChain-Project/Telco-WG/blob/29f140ebba8076e4b85a5320620397b64aa24754/OpenChain-Telco-SBOM-Guide_1.2_DRAFT_EN.md) |
| OpenChain Telco SBOM Guide | Published 1.2, 2026-11-23 UTC | Retrieved at `681dbf694bb00eaa8c14984df06771bd637d51dc`. SHA-256 `e99c130d527389a06c6792bd41406dee1bd0343ae359e20c3929b9aa224595fe`. [Pinned release text](https://github.com/OpenChain-Project/Telco-WG/blob/681dbf694bb00eaa8c14984df06771bd637d51dc/OpenChain-Telco-SBOM-Guide_EN.md) · [Release](https://github.com/OpenChain-Project/Telco-WG/releases/tag/v1.2) |
| CISA Minimum Elements | Target 2026. Exact publication status and contents unconfirmed. | Released Telco text references the CISA PDF. The cloud proxy rejected both official retrieval routes. Document hash pending. [CISA PDF](https://www.cisa.gov/sites/default/files/2026-07/2026_cisa_sbom_minimum_elements_508c.pdf) · [ASD publication URL](https://www.cyber.gov.au/publication/2026-minimum-elements-for-a-software-bill-of-materials-sbom) |
| BSI TR-03183-2 | Target v2.1.0, cited by BSI's public taxonomy. Normative text and publication details unconfirmed. | The cloud proxy rejected the BSI landing URL. Guideline PDF hash pending. [BSI landing page](https://www.bsi.bund.de/dok/TR-03183-en) |
| BSI CycloneDX property taxonomy | Public supplement v0.1.2, based on TR-03183-2 v2.1.0 | Retrieved at `1bb90e29ef97b933796ca8af9ce06cbf3779e829`. SHA-256 `b4dea5637951ad24a2ebb8a5349e45502a43842de0f285b34b136349ebab4107`. [Pinned taxonomy](https://github.com/tr-03183/tr-03183-cyclonedx-property-taxonomy/blob/1bb90e29ef97b933796ca8af9ce06cbf3779e829/README.md) |

The draft lists SPDX 2.2 and 2.3. The released 1.2 adds SPDX 3.0.1 and changes obligations including package hashes and a signed envelope. The draft is retained as the requested baseline. A maintainer decision is needed before adopting the published version for the 3.0.1 experiment or adding a qualifying 2.x output.

## Scope and evidence

**S** = source SBOM, **B** = build SBOM, **D** = delivered bytes or archive, **O** = operating evidence. Current CI evidence contains the two SBOMs, Cargo resolution, embedded inventory, ELF, hashes, local consistency checks and license material inventory. There is no reviewed distribution archive, actual delivery record, SBOM author signature or demonstrated storage agreement. The current experiment covers a source project and one x86-64 GNU executable. Keep the source and build results separate and record the reason for each applicability decision.

## Telco 1.2 draft

| Draft locator and item | Applies to and why | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| §3.1 format and version | S, B as exchanged documents | SPDX 3.0.1 JSON-LD | Check allowed version first. Both current documents use an edition outside the draft's version list. |
| §3.2 creation fields | S, B as separate documents | SPDX IDs, version, timestamp and creator organization | Confirm 2.x version, data license, ID, document name and namespace, creator, created timestamp and creator comment in a qualifying output. |
| §3.2 package identity | S, B for covered packages | IDs, names, versions and crates.io PURLs | Check package name, version, ID, supplier and download location against actual resolution and upstream records. Check the recommended PURL separately. |
| §3.2 license and copyright | S, B for covered packages | Declared expressions and original crate documents | Check declared and concluded fields, verify at least one substantive license assertion, and review copyright provenance. |
| §3.2 checksum or verification code | S, B for known subjects. Recommended | Executable hashes and Cargo.lock checksums | Associate each digest with the actual subject and algorithm. Crate archive digests describe crate archives. |
| §3.2 relationships | S, B for graph coverage | Cargo edges, SBOM roots and ELF links | Test the draft's DESCRIBES and CONTAINS requirements and package coverage against delivery scope. |
| §§3.3–3.4 machine and human readability | S, B as deliverables | JSON-LD can be parsed and inspected | Verify qualifying 2.x Tag:Value or JSON. |
| §3.5 build information | S, B as generated records | Timestamp, organization, package version and source/build type | Check 2.x creator organization, name and version of tool, plus software version and type in the creator comment. |
| §3.6 timing | D, O for each delivery | CI artifact timestamps | Match the SBOM to the delivered software version. Check that it was delivered by the time of software delivery. |
| §3.7 delivery method | D, O for each package | Gated package design | Verify archive contents. Where technically infeasible, record why and verify 18-month hosting and copying rights. |
| §3.8 encryption and storage | O for exchanged artifacts | Public artifacts and illustrative procedures | Verify protections for transport and storage, key agreements and access controls. Public availability leaves the shipping conditions unresolved. |
| §3.9 coverage and known unknowns | S, B, D for delivered software and transitive dependencies | Locked graph, embedded inventory, direct ELF links and known limitations | Reconcile delivered OSS scope and list excluded components. Review recommended commercial component coverage where relevant. |
| §§3.10–3.11 SaaS and containers | D, O if scope expands | Source and GNU executable only | Outside the current scope. Revisit if the delivery changes. |
| §3.12 digital signature | S, B, D. Recommended | Digest manifest and gated attestation design | Verify a signature against the exact bytes, signer and trust configuration. |
| §3.13 merged SBOMs | S, B if assembled from linked SBOMs | Source and build generated independently | Current workflow generates both graphs directly. Verify identities and relationships if merging is introduced. |
| §3.14 confidentiality | D, O for recipient agreements | Public illustrative policy | Review actual terms for restrictions on redistribution of relevant portions of the SBOM. |
| §4 optional notice | D if asserting compatibility | Profile result `UNKNOWN` | Consider a scoped notice after supported verification. |

For released 1.2, add §3.2 checks for the signed envelope, package identifiers and hashes, producer and relationships, §3.5 filename, and §3.6 creator/tool linkage, time, package version and type in SPDX 3.0.1. Interpret §3.2's mandatory signed envelope and §3.13's signature recommendation explicitly before implementing the check. [Released 1.2 text](https://github.com/OpenChain-Project/Telco-WG/blob/681dbf694bb00eaa8c14984df06771bd637d51dc/OpenChain-Telco-SBOM-Guide_EN.md)

## CISA 2026 provisional requirement leads

These field groups come from the published Telco 1.2 §3.2 mapping. The CISA PDF is required to determine primary locators, applicability, exceptions, requiredness and complete field and operational coverage.

| Provisional item from Telco 1.2 §3.2 | Scope to investigate | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| Author and author signature | S, B, D | CreationInfo organization and digest manifest | Confirm author evidence and verify signature subject, bytes and signer. |
| Data format name and version | S, B | SPDX JSON-LD context and official-model validation | Confirm accepted formats and versions from the PDF. |
| Generation context and timestamp | S, B, O | Source/build types, creation timestamp, commit and run | Confirm allowed context categories and compare timestamps with actual generation. |
| Tool name and version | S, B, O | Exporter Tool node and pinned workflow tools | Verify the exporter version and creator-tool link. |
| SBOM version | S, B, O | SBOM IDs and commit | Confirm revision semantics and test revision evidence across builds. |
| Component name, version and identifier | S, B | Cargo package identity, PURLs and external ELF names | Verify identity and applicability to third-party and external components. |
| Component hash value and algorithm | S, B, D | Executable SHA-256/SHA-512 and lockfile digests | Match algorithm and digest to each required subject. |
| Component producer and license | S, B, O | Declared expressions and original license documents | Verify producer and license provenance and the treatment of missing facts. |
| Dependency relationships | S, B | Cargo graph and direct ELF links | Test semantic role, coverage and unresolved entries. |
| Remaining fields and operating requirements | D, O | CI evidence and illustrative policies | Read the full primary text and enumerate additional delivery, update or evidence obligations before assessing. |

## BSI TR-03183-2 provisional requirement leads

These locators come from the BSI CycloneDX supplement. Its property encoding and cardinality statements apply to CycloneDX. Confirm normative scope, conditions and SPDX mappings against the full technical guideline.

| Lead and cited locator | Scope to investigate | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| Executable flag, §§5.2.2, 8.1.4 | S, B, D for applicable components | ELF proves the primary binary form | Confirm required subjects and compare flags with inspected bytes or proven component facts. |
| Archive flag, §§5.2.2, 8.1.5 | S, B, D where shipped as archives | Candidate design and synthetic archive tests | Verify real delivered archive bytes independently from executability. |
| Structured flag, §§3.2.1, 5.2.2, 8.1.6 | S, B, D where component scope applies | Source metadata and ELF | Verify the guideline definition, including mixed cases, against delivered artifacts. |
| Actual filename, §§3.2.1, 5.2.2 | S, B, D for applicable file components | ELF name and SBOM file element | Inspect actual filenames and archive entries. Confirm presence conditions. |
| Effective license, §§5.2.5, 6.1, 8.1.13 | S, B, O for applicable components | Declared expressions and original material | Verify selected terms against authoritative requirements and maintainer review. |
| Other component and document data, delivery and SHA-512 | S, B, D, O as determined by the full text | Executable SHA-512 and gated candidate design | Enumerate normative requirements and required digest subjects, including applicable archives, after retrieving the PDF. |

## Verification plan

1. Obtain both blocked primary documents through an authorized source. Pin publisher, exact edition, publication date, URL and SHA-256. Expand the provisional rows into individually traceable requirements and settle the Telco baseline.
2. Record applicability and rationale per requirement for each SBOM and for delivery and operating records. Keep unavailable evidence and scope ambiguities explicit.
3. Pin and verify validator coverage. Use official SHACL for SPDX structure, profile-specific checks for fields and values, graph and digest comparisons for integrity, and separate review for delivery and operation.
4. Exercise positive, missing-field, wrong-subject, wrong-hash and scope cases. Record reference and tool versions, input hashes, outcomes and replay commands. Evaluate real build and delivery artifacts when available.
