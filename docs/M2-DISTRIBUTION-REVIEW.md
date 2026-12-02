# M2 maintainer distribution review worksheet

Review scope: the proposed source delivery and x86-64 GNU executable built
with Rust 1.100.1 and the pinned Cargo.lock. The local evidence describes one
binary and its build host. Reconcile all rows against the actual candidate
and delivery inventory before recording approval. The observations and digests
are recorded separately. [Build evidence](M2-DISTRIBUTION-EVIDENCE.md) · [Static input follow-up](M2-STATIC-PROVENANCE.md)

## Evidence recheck and review readiness

The retained link capture is from the build described in the
[evidence report](M2-DISTRIBUTION-EVIDENCE.md). Rehashing both retained
executables and the three diagnostic reports reproduced their recorded digests.
A fresh build from `ef4ef78` matched the retained executable on SHA-256 and
SHA-512. The pinned Cargo.lock digest and all 16 copied inventory files
matched, including 14 Cargo files that also matched the cached crate originals
and two installed Rust notice copies. The two installed Debian package
copyright documents matched their recorded digests. The trace had 24
explicit Rust archive inputs and 14 distinct archives with positive-sized
member rows. `readelf -dW` reproduced the three direct dynamic dependencies.
`readelf --version-info` showed GLIBC_2.34 as the highest observed GLIBC
version reference. This is a property of the tested executable.

“Ready for review” means a maintainer can examine the scoped facts and initial
license candidates now. Final decisions must also use the actual proposed
delivery manifest. The scoped facts shown for investigation rows can be
reviewed now, while the questions in the final column require more evidence.

| Component and review scope | Readiness | Observed evidence | License candidates | Candidate material to include if applicable | Evidence gap and maintainer decision |
| --- | --- | --- | --- | --- | --- |
| Cargo `itoa` 1.0.19 | Ready for review | Target archive and nonzero member sections. Original MIT and Apache texts collected. | MIT or Apache-2.0 per the crate declaration. | Selected license text and applicable copyright, attribution and notice material from the pinned crate. | Confirm the terms cover the observed and delivered files. Select the applicable branch and verify required notices. |
| Cargo `memchr` 2.8.3 | Investigate inclusion | Explicit archive input. The map did not identify a positive-sized member from this Cargo archive. Original `COPYING`, `UNLICENSE` and MIT text checked against the locked crate archive. The current inventory omits `UNLICENSE`. | Unlicense or MIT per the crate declaration. | Applicable notice and selected text, including the MIT copyright and permission notice if MIT is selected. | Decide scope from the actual delivery and provenance. Check any optimized or inlined code separately from the toolchain copy. Include the original text from the inspected crate if the selected branch requires it. |
| Cargo `serde_core` 1.0.229 | Investigate inclusion | Explicit archive input. The map did not identify a positive-sized member from it. Original MIT and Apache texts collected. | MIT or Apache-2.0 per the crate declaration. | Selected text and applicable copyright and notice material where delivery includes the crate or code derived from it. | Investigate inlined or derived code and compare the delivered files. Decide the applicable branch and materials. |
| Cargo `serde_json` 1.0.154 | Ready for review | Target archive and seven members with nonzero sections. Original MIT and Apache texts collected. | MIT or Apache-2.0 per the crate declaration. | Selected license text and applicable original attribution and notices. | Verify actual obligations from the pinned crate and select the applicable branch. |
| Cargo `zmij` 1.0.23 | Ready for review | Target archive and nonzero member sections. Original MIT text collected. | MIT per the crate declaration. | Original copyright and permission terms and any applicable notices. | Confirm the material in the finished delivery and bind the decision to the component evidence. |
| Rust toolchain archives | Investigate source attribution | Eleven toolchain archive names have positive-sized member rows, including `std`, `core` and `alloc`. The installed `COPYRIGHT-library.html` and `COPYRIGHT.html` have recorded hashes. | The library notice lists Apache-2.0 or MIT for certain Rust source paths and separate terms or exceptions for others. Confirm the exact package and file for each linked contribution. | Relevant original notices, license texts, and any required source or material identified for the matched components. | Trace each observed archive member to the pinned source revision. Resolve generated and optimized code and select terms by component. |
| Toolchain `memchr` | Investigate source attribution | The toolchain archive has positive-sized member rows. The archived member source path and Rust library lockfile identify 2.8.3. The installed library notice lists 2.8.0. Cargo uses a separate 2.8.3 archive. | Unlicense or MIT for the matching 2.8.3 source archive, subject to review of the exact sysroot material. | Version-matched original license and copyright notices. | Reconcile the installed notice mismatch and review any sysroot-specific changes and obligations. |
| Native glibc startup objects | Investigate exact source and terms | Map rows for `Scrt1.o`, `crti.o` and `crtn.o`. Local Debian owner `libc6-dev:amd64` 2.41-12+deb13u4, with package copyright digest. | glibc package documentation includes LGPL and file-specific exceptions. Exact terms for the observed objects need source matching. | Corresponding original license and exception text, attribution and any source or relinking material the selected terms require. | Review the source build rules and file-level terms in the follow-up. Confirm retained sections and required delivery material. |
| Native GCC startup objects | Investigate exact source and terms | Trace names `crtbeginS.o` and `crtendS.o`. The map has positive-sized rows for `crtbeginS.o` and a zero-sized row for `crtendS.o`. Local owner `libgcc-14-dev:amd64` 14.2.0-19, with package copyright digest. | GPL terms with the GCC Runtime Library Exception are a candidate where the source files carry it and its conditions apply. | Relevant license, exception, notices and any required source or other material for the matched input. | Verify per-file terms and the exception's conditions. Use the map and source evidence to determine delivery scope. |
| Unresolved static and generated inputs | Investigate provenance | The map and trace have incomplete attribution of optimized, generated and native code. | Pending provenance and exact source terms. | Any resulting required notices, licenses, source or other deliverables after identification. | Record a supported finding or leave the input unresolved. Repeat link capture on the candidate runner if the bytes or toolchain differ. |
| External dynamic dependencies | Ready for direct-link review; inspect candidate contents | ELF names `ld-linux-x86-64.so.2`, `libc.so.6` and `libgcc_s.so.1`. The trace also includes link-time libraries absent from `DT_NEEDED`. | Recipient system package terms vary. If any shared library is bundled, verify its actual package and license. | Record external dependencies and supported ABI. Review license, notice and source material for any library actually delivered. | Inspect candidate contents and confirm which libraries recipients provide. Determine supported platforms and revisit obligations if the packaging boundary changes. |

Record each final choice against the actual inventory ID and SHA-256 evidence
required by the release procedure. Resolve the `rust-std`,
`native-static-inputs` and `external-dynamic-libraries` review entries and
the required Cargo entries before approving distribution. The worksheet
leaves all approval decisions to the maintainer. The observed release decision
is `BLOCKED`. A local `python scripts/distribution.py package` attempt stopped
at the pending binary obligations review, and no candidate archive was
created. The overall release decision also reports incomplete checklist and
SBOM quality, pending authorization verification and assurance exporters,
and incomplete independent verification. Actual archive content, ABI support
and recipient-supplied library assumptions still need verification.
[Release procedure](BINARY-RELEASE.md) · [Approval record](../compliance/records/binary-review.json)

## Proposed materials for maintainer review

The table gives candidates for the observed build. Record the selected
license, obligations, source or other deliverables, and hashes against the
actual distribution inventory before approval. Review source delivery
separately from the executable and any files bundled with it.

| Input and delivery scope | Candidate material | Evidence for review | Open evidence and maintainer decision |
| --- | --- | --- | --- |
| Rust toolchain `memchr` 2.8.3, observed in the executable | The original 2.8.3 `COPYING`, the selected `LICENSE-MIT` or `UNLICENSE`, and applicable version-matched attribution. Keep the installed Rust notices available to review the other toolchain content. | The positive-sized archive member's source path and pinned Rust library lockfile point to 2.8.3. The installed library notice identifies 2.8.0. The matching 2.8.3 registry archive contains the original terms. | Confirm whether the toolchain copy has changes affecting delivery and reconcile the 2.8.0 notice. Decide the license branch and whether to add a version-specific notice. |
| Cargo `memchr` 2.8.3, source or possibly derived binary code | The matching original `COPYING` and selected `LICENSE-MIT` or `UNLICENSE`. The current inventory already contains the first two files; `UNLICENSE` would need explicit inclusion if selected. | The Cargo archive is a separate linker input with zero observed positive-sized member rows. Its lock checksum matches the registry archive. | Check for inlined or copied code before deciding binary scope. Check whether the crate itself is included in the proposed source delivery. |
| Cargo `serde_core` 1.0.229, source or possibly derived binary code | Original `LICENSE-MIT` or `LICENSE-APACHE` and any applicable notices for the chosen branch. | Zero positive-sized rows from the explicit archive. Symbols in `serde_json` output refer to `serde_core` traits. Both license texts are in the locked registry archive. | Attribute any implementation bytes separately from references to traits. Review source delivery and select terms for the material actually included. |
| glibc PIE startup objects in the executable | `COPYING.LIB`, copyright and applicable file-level linking grants for the observed sections. Add any required source, attribution or relinking material after review. | Positive-sized `Scrt1.o`, `crti.o` and `crtn.o` sections and patched Debian build rules. The startup and ABI-note sources carry a linking exception. The examined `csu/init.c` header does not carry that exception. | Confirm retained sections and terms for each input. The same-version glibc binary package and Debian source descriptor signature remain unverified. |
| GCC startup objects in the executable | Original `COPYING3`, `COPYING.RUNTIME` and applicable attribution. Record any additional obligations after checking the exception conditions. | `crtbeginS.o` has positive-sized sections. `crtendS.o` has a zero-sized map entry. Both installed objects match the downloaded Debian package bytes and trace to `libgcc/crtstuff.c`. | Evaluate the GCC exception for the actual Target Code, independent modules and compilation process. Recheck delivery scope if a later build incorporates more sections or ships objects separately. |

The original terms, pinned source locators and input hashes are recorded in
the static input report. The `e8463c7` inventory matched the prior observed
inventory SHA-256 `eb46441f34b1e9b8fd104134c8561358b1e064d2160d904702eb1d7c469a28af`.
The package command again stopped at the pending binary obligations review.
[Static input provenance](M2-STATIC-PROVENANCE.md)

## Binding link evidence to the reviewed binary

Use `output/link-evidence.json` from the CI run that produced the
reviewed `binary-info.json`. Check the commit, run ID and both executable
digests. A `MATCHED` report binds the focused link observations to the
normal build. A `MISMATCH` report keeps the attribution on the diagnostic
build. An `ERROR` report leaves normal-build attribution unresolved.

The local observation on `a5635f5` measured byte-identical builds, but
the added GitHub Actions step has not run. The CI evidence is still
needed for conclusions about exact retained Cargo, glibc and GCC inputs.
After collection, compare the observed build to the inventory, select
version-matched notices, review the applicable native exceptions and
identify any remaining inlined or generated code. Distribution approval
remains `pending`.
[Link summary procedure and measured observations](M2-DISTRIBUTION-EVIDENCE.md#link-evidence-for-the-ci-build)
