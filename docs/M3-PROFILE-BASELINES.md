# M3 profile references and applicability

Reference check: 2026-12-02 JST. All three profile results remain `UNKNOWN` for both SPDX 3.0.1 documents. The checks below are proposed. Official-model SHACL and local consistency passes are existing evidence. [M2 CI evidence](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46761827360)

## Reference register

| Material | Version and publication status | Retrieval and immutable reference |
| --- | --- | --- |
| OpenChain Telco SBOM Guide | Requested public English 1.2 draft | Retrieved at `29f140ebba8076e4b85a5320620397b64aa24754`. SHA-256 `3098927bb19a80e97a0fc6a115dafdc5fc2d8915008b41f86fe182d5995c9fb2`. [Pinned draft](https://github.com/OpenChain-Project/Telco-WG/blob/29f140ebba8076e4b85a5320620397b64aa24754/OpenChain-Telco-SBOM-Guide_1.2_DRAFT_EN.md) |
| OpenChain Telco SBOM Guide | Published 1.2, 2026-11-23 UTC | Retrieved at `681dbf694bb00eaa8c14984df06771bd637d51dc`. SHA-256 `e99c130d527389a06c6792bd41406dee1bd0343ae359e20c3929b9aa224595fe`. [Pinned release text](https://github.com/OpenChain-Project/Telco-WG/blob/681dbf694bb00eaa8c14984df06771bd637d51dc/OpenChain-Telco-SBOM-Guide_EN.md) · [Release](https://github.com/OpenChain-Project/Telco-WG/releases/tag/v1.2) |
| CISA Minimum Elements | CISA and co-authors, published 2026 edition v2.1, dated 2026-07-29, TLP:CLEAR. Cover and revision history pp. 1–2. | Supplied 23-page PDF inspected on 2026-12-02 JST. SHA-256 `1faeda1ee6c4420a84991edf3c1d526bd3789716c41214a1139822c8ec3c3873`. [CISA publication page](https://www.cisa.gov/resources-tools/resources/2026-minimum-elements-software-bill-materials-sbom) · [Defense Department PDF](https://media.defense.gov/2026/Jul/29/2003971159/-1/-1/1/CSI_2026_cisa_sbom_minimum_elements_508c.PDF) |
| BSI TR-03183-2 | Federal Office for Information Security, published English Part 2 v2.1.0, dated 2025-08-20. Cover and document history pp. 1–2. | Supplied 37-page PDF inspected on 2026-12-02 JST. SHA-256 `dda0ccd9b6148571d1d12241a1618b30027f22bc15e24248fdd21a011e62845c`. [BSI publication page](https://www.bsi.bund.de/dok/TR-03183-en) · [BSI PDF](https://www.bsi.bund.de/SharedDocs/Downloads/EN/BSI/Publications/TechGuidelines/TR03183/BSI-TR-03183-2_v2_1_0.pdf?__blob=publicationFile&v=6) |
| BSI CycloneDX property taxonomy | Public supplement v0.1.2, based on TR-03183-2 v2.1.0 | Retrieved at `1bb90e29ef97b933796ca8af9ce06cbf3779e829`. SHA-256 `b4dea5637951ad24a2ebb8a5349e45502a43842de0f285b34b136349ebab4107`. [Pinned taxonomy](https://github.com/tr-03183/tr-03183-cyclonedx-property-taxonomy/blob/1bb90e29ef97b933796ca8af9ce06cbf3779e829/README.md) |

The maintainer selected published Telco 1.2 as the assessment baseline for the current SPDX 3.0.1 output. The draft lists SPDX 2.2 and 2.3 and remains a historical comparison. The release adds SPDX 3.0.1 and changes obligations including package hashes and a signed envelope. [Published version verification table](M3-TELCO-1.2-VERIFICATION.md)

The CISA and BSI digests identify the supplied PDFs. The official URL
requests returned HTTP 403 from this environment, so byte-equivalence with
the download URLs and BSI's latest available edition remain unverified.

## Scope and evidence

**S** = source SBOM, **B** = build SBOM, **D** = delivered bytes or archive, **O** = operating evidence. Current CI evidence contains the two SBOMs, Cargo resolution, embedded inventory, ELF, hashes, local consistency checks and license material inventory. There is no reviewed distribution archive, actual delivery record, SBOM author signature or demonstrated storage agreement. The current experiment covers a source project and one x86-64 GNU executable. Keep the source and build results separate and record the reason for each applicability decision.

## Telco 1.2 draft comparison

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

## CISA 2026 and BSI 2.1.0

The supplied documents match the requested editions. The primary-source
tables replace the provisional leads derived from Telco and the BSI
CycloneDX supplement. They distinguish SPDX data from delivery and operating
evidence and retain the applicability conditions of each publication.
[CISA verification table](M3-CISA-2026-VERIFICATION.md) · [BSI verification table](M3-BSI-2.1.0-VERIFICATION.md)

## Verification plan

1. Use the pinned primary sources and verification tables. Before an assessment, confirm the BSI edition applicable to actual delivery under §7 and record the input reference digests.
2. Record applicability and rationale per requirement for each SBOM and for delivery and operating records. Keep unavailable evidence and scope ambiguities explicit.
3. Pin and verify validator coverage. Use official SHACL for SPDX structure, profile-specific checks for fields and values, graph and digest comparisons for integrity, and separate review for delivery and operation.
4. Exercise positive, missing-field, wrong-subject, wrong-hash and scope cases. Record reference and tool versions, input hashes, outcomes and replay commands. Evaluate real build and delivery artifacts when available.
