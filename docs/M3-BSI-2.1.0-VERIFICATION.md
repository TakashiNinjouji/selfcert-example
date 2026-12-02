# BSI TR-03183-2 v2.1.0 verification plan

Baseline: German Federal Office for Information Security (BSI), English
Part 2, version 2.1.0, dated 2025-08-20 in the document history (p. 2).
The source and build profile results remain `UNKNOWN`. References use the
PDF section and printed table numbers. [Reference register](M3-PROFILE-BASELINES.md)

**S** = source SBOM, **B** = build SBOM, **D** = delivery artifact,
**O** = operating evidence. Classify each component first. A logical,
identified, referenced or fully described component can have different
requirements. Conditional additional fields and optional fields retain
their conditions. Use the guidance's SPDX mapping in §8.2 for encoding.
The CycloneDX property taxonomy is a supplemental source.

| Primary locator and item | Applicable subject and rationale | Existing evidence | Gap and proposed verification |
| --- | --- | --- | --- |
| §3.1 graph, software version and revisions | S, B, O for each primary component. | SPDX graphs, Cargo versions and run commits. | Confirm required relationships, one SBOM per software version, and revised SBOMs for corrections or additional data. Track version changes for modified components and applicable parents. |
| §3.1 vulnerability information | S, B as static inventories. | RustSec output is separate from the SBOM. | Scan the actual graph for embedded vulnerability content and verify separate advisory or VEX handling where applicable. |
| §§3.2.1–3.2.3 component and linker scope | S, B, D according to component type and observed build. | Logical Cargo packages, ELF executable, link map and trace. | Account for primary component, executable and archive files. Match actual linked inputs and distinguish assembly-related unavailable fields from ordinary gaps. |
| §§3.2.4–3.2.5 identified and referenced components | S, B for components outside full description and linked BOMs. | Cargo IDs and direct external ELF names. | Verify creator, name, version and identifiers for identified components. For referenced components verify creator, name, version, linked BOM availability and consistency. |
| §4 format and official version | S, B. Both are generated as SPDX 3.0.1 JSON-LD. | Official-model SHACL pass. | Validate JSON and the officially released model. Check transitional requirements before claiming applicability at delivery. |
| §5.1 recursive resolution and depth | S, B, D for delivered and first out-of-scope components. | Locked Cargo graph, embedded inventory and direct ELF links. | Recursively trace each path through delivered scope to the first external component and identify it unambiguously. Confirm build-equivalent data and separately list instances with differing metadata. |
| §5.1 references and field precedence | S, B, O where other compliant BOMs are used. | The current graphs are generated directly. | Verify referenced, identified and fully described precedence. Check type, scope, availability and required fields in any future linked BOM. |
| §5.2.1 Table 2, SBOM creator | S, B. Attribute creation of the document. | Creator Organization node. | Verify authoritative email or fallback URL and mapping per §8.2. |
| §5.2.1 Table 2, timestamp | S, B. Identify actual compilation of the data. | UTC creation timestamp. | Validate format and correspondence to the recorded generation. Treat UTC as a recommendation. |
| §5.2.2 Table 3, component creator | S, B for covered components. | Crate sources and package IDs. | Verify originator contact email or fallback URL from actual upstream records. Keep supplier and creator roles separate. |
| §5.2.2 Table 3, component name | S, B for covered components. | Cargo package names and executable and ELF names. | Compare assigned names against versioned sources. Use actual filename where the guideline requires a fallback. |
| §5.2.2 Table 3, component version | S, B per covered component. | Cargo versions and build/toolchain evidence. | Preserve producer versions. Test the RFC 3339 file metadata fallback only where no assigned version exists. |
| §5.2.2 Table 3, actual filename | S, B, D for applicable file components. | ELF file and candidate design. | Compare filenames against delivered files. Keep paths and logical names separate and record allowed omissions with evidence. |
| §5.2.2 Table 3, dependencies and completeness | S, B per component. | Cargo and ELF edges plus limits. | Verify direct relations including containment and explicitly record completeness with §8.2 mapping. |
| §5.2.2 Table 3, distribution licenses | S, B, D. Terms under which recipients can use the component. | Original Cargo declarations and local license material. | Correlate with actual delivery and reviewer findings. Verify distribution terms separately from original and effective license terms. |
| §5.2.2 Table 3, deployable SHA-512 | S, B, D for applicable deployable file subjects. | Primary executable SHA-512 and verified local comparison. | Recompute from the actual deployable bytes, including applicable release archive subjects. Document scoped exceptions. |
| §5.2.2 Table 3, executable property | S, B, D for applicable file components. | ELF inspection of the primary executable. | Classify each actual file and test §8.2 encoding. |
| §5.2.2 Table 3, archive property | S, B, D for applicable file components. | Candidate archive design and synthetic fixtures. | Inspect actual delivery bytes and classify archive status independently of executability. |
| §5.2.2 Table 3, structured property | S, B, D for applicable file components. | ELF and source metadata. | Determine whether content metadata is retained. Test mixed structured and unstructured components against the guideline rule. |
| §5.2.3 Table 4, SBOM URI | S, B, D where it exists and is representable. | Document SPDX IDs and CI artifact URLs. | Verify the assigned URI identifies the exact SBOM and remains resolvable where intended. |
| §5.2.4 Table 5, source code URI | S, B where it exists and is representable. | Crate registry and repository context. | Verify the exact used source revision where available, or the qualifying source repository fallback. |
| §5.2.4 Table 5, deployable URI | S, B, D where it exists and is representable. | Conditional packaging design. | Check the URI points directly to the exact deployable artifact. |
| §5.2.4 Table 5, other identifiers | S, B where available, including identified scope. | Crates.io PURLs. | Verify stable identifiers against actual component identity and account for missing external IDs. |
| §5.2.4 Table 5, original licenses | S, B where they exist and are representable. | Declared Cargo expressions and notices. | Compare to what the producer assigned and verify §6.1 encoding. |
| §5.2.5 Table 6, effective license | S, B, O where optionally recorded. | Maintainer review worksheet and original notices. | Verify terms under which the SBOM creator uses the component. Keep optionality and distinguish from distribution terms. |
| §5.2.5 Table 6, source hash | S, B where optionally recorded. | Lockfile checksums describe crate archives. | Specify exact source subject and calculation method before reporting any source digest. |
| §5.2.5 Table 6, security.txt URL | S, B, O where optionally recorded. | Project security policy document. | Verify an actual creator security.txt URL and its scope if reported. |
| §6.1 license expressions and exceptions | S, B, D for referenced license terms. | SPDX expressions and collected original text. | Validate identifiers, operators and exceptions, use the prescribed fallback order for unidentified terms, and match supplied text to those identifiers. |
| §7 transitional rules | D, O at generation and delivery. | Pinned PDF and issue date. | Confirm the most recent available guideline at assessment time, any six-month predecessor exception and the version applicable at actual delivery. |

Test classifier, required-field, conditional omission, dependency-depth,
license and hash cases independently. Resolve each proposed encoding against
§8.2 before implementing a validator. Evaluate the same versioned inputs
separately for the source and build graphs and verify applicable delivery
requirements against real artifacts.
