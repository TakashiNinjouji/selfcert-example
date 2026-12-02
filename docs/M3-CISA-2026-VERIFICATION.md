# CISA 2026 Minimum Elements verification plan

Baseline: CISA and co-authoring organizations, version 2.1, published
2026-07-29, TLP:CLEAR. Locators use the printed page numbers in the supplied
PDF. Appendix A (p. 19) lists 17 data fields. The Practices and Processes
section (pp. 13–14) identifies six operating expectations. The source and
build profile results remain `UNKNOWN`. [Reference register](M3-PROFILE-BASELINES.md)

**S** = source SBOM, **B** = build SBOM, **D** = delivered artifact,
**O** = operating evidence. S and B include the target component and the
enumerated subcomponents for their respective lifecycle contexts.

| Primary locator and element | Applicable subject and rationale | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| p. 8, SBOM Author | S, B. Attribute the generating entity. | CreationInfo points to an Organization. | Resolve and verify the author identity and distinguish it from tool and component producer identities. |
| pp. 8–9, SBOM Author Signature | S, B, D. Authenticate each exact SBOM. | File digests and conditional attestation design. | Verify an attributable signature with accepted cryptography and trust material against the delivered bytes. Test altered and swapped payloads. |
| p. 9, SBOM Data Format Name | S, B for interchange. | SPDX context and JSON-LD files. | Confirm how the consumer obtains the format name. Check format identification and ingestion. |
| p. 9, SBOM Data Format Version | S, B for interchange. | `CreationInfo.specVersion` of 3.0.1 and SHACL results. | Match the declared version to the official model and record deprecation status at evaluation time. |
| p. 9, SBOM Generation Context | S, B, O. Lifecycle phase determines available data. | Source/build types and separate generation paths. | Compare stated phase and granularity to the actual Cargo and executable collection. |
| p. 9, SBOM Timestamp | S, B, O for the latest SBOM edit. | UTC creation time and CI timestamps. | Validate against RFC 9557 and compare with the last change and revision records. |
| p. 9, SBOM Tool Name | S, B, O. Identify the generator or editor. | Exporter Tool node and CI invocation. | Verify the name and resolve the association to the actual tool used. |
| p. 10, SBOM Tool Version | S, B, O to reproduce or investigate tool output. | Pinned workflow, script source and commit. | Record the applicable exporter version or an explicit unknown when no version identifier exists. |
| p. 10, SBOM Version | S, B, O per component-name/version pair. | SBOM IDs and Git commits. | Test distinct revisions and timestamps for corrected data about the same component version. |
| pp. 10–11, Component Producer | S, B for target and subcomponents. | Registry sources and package identities. | Verify the entity that created the component against attributable upstream evidence. Mark unknown provenance explicitly. |
| p. 11, Component Dependency Relationship | S, B for the dependency graph. | Cargo edges, direct ELF links and M2 link observations. | Confirm direction and operational scope. Check omitted or unavailable deeper relationships. |
| p. 11, Component Hash Value | S, B, D for executable component artifacts. | Primary executable SHA-256 and SHA-512. Cargo.lock records different subjects. | Recompute from exact executable bytes and use the defined unknown state when bytes are unavailable. Crate archive checksums describe source archives. |
| pp. 11–12, Component Hash Algorithm | S, B, D for recorded component hashes. | Hash algorithms attached to the primary file. | Check the approved algorithm, IANA name and correspondence to each digest and subject. |
| p. 12, Component Identifiers | S, B per target and subcomponent. | SPDX IDs and crates.io PURLs. | Validate at least one attributable identifier per covered component and include supported alternative identifiers where available. |
| p. 12, Component License | S, B for available terms. | Declared expressions and original texts for crates. | Verify resolvable license IDs or an authoritative reference when an ID is unavailable. Record proprietary conditions or unknown terms where relevant. |
| p. 12, Component Name | S, B for human identification. | Cargo package and external ELF names. | Compare to names assigned by the producer. Record supported aliases where relevant. |
| p. 13, Component Version | S, B per target and subcomponent. | Cargo versions and external ELF names. | Compare producer-assigned version to evidence. Use explicit unknown when the producer did not provide it. |
| p. 13, Accommodation of Updates | O for corrections. | Version control and illustrative procedures. | Verify a correction workflow, ownership and evidence of timely revised delivery. |
| p. 13, Coverage | S, B, D. Include transitive dependencies and distinct instances. | Locked graph, ELF inventory and recorded gaps. | Compare scope to actual artifacts and distinguish instances with different metadata. Verify recipients can resolve any linked SBOMs. |
| p. 13, Distribution and Delivery | D, O for authorized recipients. | Development CI artifacts and gated packaging. | Check prompt, version-specific delivery and actual access by authorized users and tools. |
| pp. 13–14, Explicitly Identifying Unknown Information | S, B, O for missing data. | Build limitations and missing external versions. | Check per-field unknown versus withheld treatment. Verify a recipient process for redacted security information. |
| p. 14, Frequency | S, B, O per version, update or correction. | CI regenerates development evidence. | Match applicable releases, new builds and corrections to SBOMs. Exercise revised delivery. |
| p. 14, Machine-Processable Data | S, B, O for production and consumption. | SPDX 3.0.1 parsing and SHACL gates. | Test downstream ingestion of the released format and document how support is reviewed. |

Check positive and negative fixtures before assessing real artifacts. Retain
the primary document hash, tested SBOM hashes, versioned methods,
applicability decisions and missing evidence for each result. The guidance
sets minimum elements. Legal applicability is outside this experiment.
