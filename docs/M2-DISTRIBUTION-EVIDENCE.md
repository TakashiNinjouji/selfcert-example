# M2 distribution evidence for review

This local observation used `1037754` with the evidence-collection changes in the working tree. The target was `x86_64-unknown-linux-gnu`, with Rust 1.100.1 (`20ddd0171`) and the checked-in Cargo.lock. The lockfile SHA-256 was `a4c5c7ef370ead1d3b06f4fc1461cfbf738b88579358b3223b3a6add907bd26d`. GitHub Actions can use different native tools and libraries.

## Reproduce the collection

Activate the pinned tools as described in the [README](../README.md) and run the following from the repository root.

```bash
python -m unittest discover -s tests -v
python scripts/run_checks.py
jq -e 'length == 6 and all(.[]; .exit == 0)' output/technical-results.json
python scripts/assess_checklist.py
python scripts/sbom_quality.py
python scripts/decision.py > output/decision.json
python scripts/link_evidence.py
python scripts/manifest.py create
python scripts/manifest.py verify
```

The technical checks invoke `cargo auditable build --release --locked --target x86_64-unknown-linux-gnu`. The diagnostic command uses `cargo auditable rustc` with the same profile, target and lockfile in an isolated Cargo target directory. Its `evidence.json` binds the compiler driver's link arguments, linker trace, map and ELF inspection to the diagnostic executable and compares it byte for byte with the normal executable. A mismatch limits the linker observations to the diagnostic build. Review raw reports before sharing, as they include local build paths.

## Local build observations

The executables were byte-identical. SHA-256 was `e102b23a8a4641093a321ae374a005897e227faca3d7ef18a317c3abff46ee02`. SHA-512 was `8f812b7322c71cbbf5c55cf3b0638f04e54361ec6cb76572f56e940a7bc8910891032b585b8e10c8b4fe93d28d4902503336655a2d323cd9393764bc81b9aff3`. Raw reports are in the local `.cache/link-evidence-1vlqqn2o/`. The SHA-256 of `evidence.json` is `521af54439742744f18a5408f88184872a25b050f8145f55f41ad7246c1af5cb`.

| Evidence | Observation and review scope |
| --- | --- |
| Compiler driver's arguments | 24 explicit Rust archive arguments and seven named system library flags. The archives include the five Cargo dependencies and toolchain inputs such as `libstd` and `libcompiler_builtins`. Two distinct `memchr` archives occur, one from Cargo and one from the toolchain. |
| LLD map, nonzero-sized input sections | Rows name members from 14 Rust archives. Cargo-side members were observed for `serde_json` (7), `itoa` (1) and `zmij` (1). Toolchain-side rows came from `addr2line`, `adler2`, `alloc`, `core`, `gimli`, `memchr`, `miniz_oxide`, `object`, `panic_unwind`, `rustc_demangle` and `std`. Positive-sized rows identify sections assigned to output. Inlined, optimized, generated and other native code origins remain open. |
| Native startup objects | The trace included `Scrt1.o`, `crti.o`, `crtn.o`, `crtbeginS.o` and `crtendS.o`. All except `crtendS.o` had positive-sized rows in the map. The first three come from `libc6-dev:amd64` 2.41-12+deb13u4. The last two come from `libgcc-14-dev:amd64` 14.2.0-19. The trace and map also show generated project objects and embedded audit data. |
| ELF dynamic section | `DT_NEEDED` lists `ld-linux-x86-64.so.2`, `libc.so.6` and `libgcc_s.so.1`. The loader is `/lib64/ld-linux-x86-64.so.2`. The trace also included `libm.so.6` and `libmvec.so.1`, which were absent from `DT_NEEDED`. Build-host versions and symbol requirements do not determine the versions a recipient installs. |

## License and notice review inputs

`output/distribution-inventory.json` records each copied file and its hash. Its observed SHA-256 was `eb46441f34b1e9b8fd104134c8561358b1e064d2160d904702eb1d7c469a28af`. Rust notices came from `share/doc/rust/` within the installed Rust 1.100.1 sysroot.

| Notice or installed package document | SHA-256 |
| --- | --- |
| `share/doc/rust/COPYRIGHT-library.html` | `626556344c12679d7cab2c1aa2ce80de01937b62c2c88c62f0650a469be18799` |
| `share/doc/rust/COPYRIGHT.html` | `d5a611d33c23248dec086ca86ce6123ecfc26b2b9666e34beaa4dda012d53e4b` |
| `/usr/share/doc/libc6-dev/copyright` | `f5788886720a2605a946e81d571e6c8162b09f58d2e2ceb8d36e5768fccd850d` |
| `/usr/share/doc/libgcc-14-dev/copyright` | `20390f8a6f3b1e4d7cb45dd8652dabb259bbef688cbad839bcdb0b9ba7252f79` |

| Cargo dependency | Declared expression | Original material collected |
| --- | --- | --- |
| `itoa` 1.0.19 | MIT OR Apache-2.0 | `LICENSE-MIT`, `LICENSE-APACHE` |
| `memchr` 2.8.3 | Unlicense OR MIT | `COPYING`, `LICENSE-MIT` |
| `serde_core` 1.0.229 | MIT OR Apache-2.0 | `LICENSE-MIT`, `LICENSE-APACHE` |
| `serde_json` 1.0.154 | MIT OR Apache-2.0 | `LICENSE-MIT`, `LICENSE-APACHE` |
| `zmij` 1.0.23 | MIT | `LICENSE-MIT` |

Each crate's README is also retained. The original `memchr` `COPYING` describes dual licensing, and the MIT file includes its copyright and permission notice. The installed Rust library notice lists a `memchr` 2.8.0 entry, distinct from Cargo's 2.8.3 entry. Confirm the exact toolchain archive identity and its terms separately. The reviewer must confirm applicable license branches, copyright notices and required source or other materials. For native objects, trace installed package ownership to the corresponding source and check actual terms, exceptions and delivery obligations. The installed package documents are starting points for that review.

Local verification passed 21 Python tests, six technical checks, both official SPDX 3.0.1 SHACL and consistency checks, and four Gemara CUE validations. The evidence manifest verified. The maintainer's review and actual candidate archive verification remain pending. Release readiness is `BLOCKED` by the incomplete checklist, unresolved SBOM quality, and pending authorization verification, assurance exports and independent verification. [Release procedure](BINARY-RELEASE.md) · [Implementation status](IMPLEMENTATION-STATUS.md)

## Link evidence for the CI build

The existing evaluate job runs the collector after the normal locked
release build and technical checks. The diagnostic build uses a separate
Cargo target directory in the same checkout and runner. The collector
compares the normal executable with `output/binary-info.json`, checks the
checked-in lockfile, and compares the normal and diagnostic bytes. The existing evidence
manifest includes `output/link-evidence.json` alongside the SBOM and
other technical reports.

```bash
python scripts/run_checks.py
jq -e 'length == 6 and all(.[]; .exit == 0)' output/technical-results.json
python scripts/link_evidence.py --public-report output/link-evidence.json
jq '{status,evidenceScope,commit,github,runner,lockSha256,referenceExecutable,
     diagnosticExecutable,byteIdentical,observations,diagnosticElf}' output/link-evidence.json
```

| Summary status | Attribution |
| --- | --- |
| `MATCHED` | The linker evidence applies to both binaries after the SHA-256, SHA-512 and byte comparisons agree. |
| `MISMATCH` | Observations describe the diagnostic executable. The report includes sizes, the first differing byte offset and ELF metadata comparison to guide follow-up. |
| `ERROR` | Collection or validation failed. The report records a sanitized stage and retains any available comparison and diagnostic exit information. The normal executable has no linker attribution from this report. |

The report records the commit, CI run and attempt when present, selected
runner labels, Rust compiler identity, lockfile digest and both executable
hashes. It publishes only counts, allowlisted section families, focused
archive origins, native object names, direct ELF dependencies and hashes
of the underlying reports. The raw trace, command, map and executables
stay in the ignored local target or cache. The summary currently
recognizes the LLD map format. It counts positive-sized map rows rather
than claiming a complete static inventory.

On local Linux x86-64, the two release builds at `a5635f5` with this
change in the worktree matched byte for byte. Both had SHA-256
`e102b23a8a4641093a321ae374a005897e227faca3d7ef18a317c3abff46ee02`
and SHA-512
`8f812b7322c71cbbf5c55cf3b0638f04e54361ec6cb76572f56e940a7bc8910891032b585b8e10c8b4fe93d28d4902503336655a2d323cd9393764bc81b9aff3`.
The summary measured 24 Rust archive arguments and 14 distinct archives
with positive-sized member rows. The three direct ELF dependencies were
`ld-linux-x86-64.so.2`, `libc.so.6` and `libgcc_s.so.1`.

| Focused input | Local observations | Remaining review |
| --- | --- | --- |
| Cargo `memchr` and `serde_core` | Each appears as a linker archive argument. Zero positive-sized member rows from either archive. | Establish any inlined or copied contributions and review the source shipment separately. |
| Toolchain `memchr` | One archive argument and four positive-sized rows spanning `.text`, `.data` and `.eh_frame`. | Match the exact archive and resolve the version discrepancy in the installed notice. |
| glibc startup objects | `Scrt1.o`, `crti.o` and `crtn.o` appear in the linker trace and have positive-sized rows. | Identify exact packages on the intended CI runner and determine whether their file-level grants apply. |
| GCC startup objects | `crtbeginS.o` and `crtendS.o` appear as inputs. Only `crtbeginS.o` has positive-sized rows. | Verify the actual runner inputs and the runtime exception's build conditions. |

All 57 Python tests, the six technical checks and workflow lint passed
locally. The latest baseline push run `46835196980` succeeded on
`a5635f5` before this change. The local observation has no GitHub run ID.
The added step and its actual CI link attribution await a signed PR run.
[Baseline push run](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46835196980)
