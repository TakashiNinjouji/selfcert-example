# M2 static input provenance

This local Debian x86-64 GNU observation extends the [distribution
worksheet](M2-DISTRIBUTION-REVIEW.md) and the evidence for A04, A18 and A32.
The clean `0aef363` diagnostic build used Rust 1.100.1
(`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`) and the pinned project lockfile.
The normal and diagnostic executables were byte-identical.

| Subject | Digest |
| --- | --- |
| Normal and diagnostic executable SHA-256 | `e102b23a8a4641093a321ae374a005897e227faca3d7ef18a317c3abff46ee02` |
| Normal and diagnostic executable SHA-512 | `8f812b7322c71cbbf5c55cf3b0638f04e54361ec6cb76572f56e940a7bc8910891032b585b8e10c8b4fe93d28d4902503336655a2d323cd9393764bc81b9aff3` |
| `evidence.json` SHA-256 | `5ef88671f3c8d9ea397a8c97000628113fc87072ddfeba24f16f1387327eb0ea` |

The local capture in `.cache/link-evidence-_2lkwkdl/` contains the command,
toolchain, both executable digests, ELF report, link arguments and map.
The three raw report hashes match `evidence.json`. The arguments name 24
Rust archives and the map names 14 with positive-sized member rows. The
row counts below count sections, so multiple rows can belong to one member.

## Rust and Cargo inputs

| Subject | Observed input and output | Source and terms checked | Remaining review |
| --- | --- | --- | --- |
| Cargo `memchr` 2.8.3 | Project archive `libmemchr-c59bc4f97459d702.rlib` is a link argument with zero positive-sized member rows. | The registry archive digest matches both Cargo lockfiles. The original crate contains `COPYING`, `UNLICENSE` and `LICENSE-MIT` for the declared Unlicense-or-MIT choice. | Establish any copied or inlined Cargo-side code. Review both dependency origins and select version-matched notices and terms for the scope actually delivered. |
| Cargo `serde_core` 1.0.229 | Project archive `libserde_core-700d357caa12c55d.rlib` is a link argument with zero positive-sized member rows. The map and executable symbol table name `serde_core` traits in instantiated methods emitted by `serde_json` members. | The registry archive digest matches the project lockfile. The archive contains the original MIT and Apache-2.0 texts. | The trait references corroborate the source dependency. Establish whether any specific `serde_core` implementation bytes are represented in other units before deciding binary scope. |
| Toolchain `memchr` | Sysroot archive `libmemchr-1fec00c701673c1f.rlib` has four positive-sized rows from one member, including code at `0x47de0` and `0x47fb0`. The member contains a registry source path naming `memchr-2.8.3`. | Rust's pinned library lockfile names 2.8.3 with the same source archive checksum as the project. The installed `COPYRIGHT-library.html` names 2.8.0. Both archives remain distinct link inputs despite the version match. | Reconcile the installed notice with the matching 2.8.3 originals and document the license branch and attribution used for delivery. Registry archive identity does not establish all source modifications or compile flags of the sysroot copy. |
| Rust `std`, `core` and `alloc` | The respective toolchain archives have 1016, 261 and 69 positive-sized member rows. Other sysroot archives also have positive-sized rows. | The manifests for these three libraries at the compiler revision declare MIT OR Apache-2.0. Retrieved the corresponding root `LICENSE-MIT` and `LICENSE-APACHE`. The installed Rust notices provide further, path-specific terms. | Match remaining sysroot members, generated code, vendored inputs and exceptions to exact sources. Confirm the notice and source deliverables with the maintainer. |

Pinned Rust source SHA-256 for [`library/Cargo.lock`](https://github.com/rust-lang/rust/blob/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/library/Cargo.lock) is
`45e36114b9fbeb1a778c470ea4e3a6e31b9ac2029de0d9a7077abac757ec0b29`.
[`std`, `core`, `alloc` and root terms](https://github.com/rust-lang/rust/tree/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf)

| Registry archive or original text | SHA-256 |
| --- | --- |
| `memchr-2.8.3.crate` | `cf8baf1c55e62ffcace7a9f06f4bd9cd3f0c4beb022d3b367256b91b87513d98` |
| `memchr-2.8.3/UNLICENSE` | `7e12e5df4bae12cb21581ba157ced20e1986a0508dd10d0e8a4ab9a4cf94e85c` |
| `memchr-2.8.3/LICENSE-MIT` | `0f96a83840e146e43c0ec96a22ec1f392e0680e6c1226e6f3ba87e0740af850f` |
| `serde_core-1.0.229.crate` | `67dca2c9c51e58a4791a4b1ed58308b39c64224d349a935ab5039aa360942a48` |
| `serde_core-1.0.229/LICENSE-MIT` | `23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3` |
| `serde_core-1.0.229/LICENSE-APACHE` | `62c7a1e35f56406896d7aa7ca52d0cc0d272ac022b5d2796e7d6905db8a3636a` |

The existing inventory captures `COPYING` and `LICENSE-MIT` for `memchr`.
If the reviewer chooses the Unlicense, record the original `UNLICENSE` text
in the reviewed delivery materials.

## Native startup objects

Debian source versions match the installed package metadata. The source
tarballs matched the SHA-256 entries in their downloaded `.dsc` files.
`dpkg-source -x` could extract them and reported that it could not verify the
inline signatures. The five objects matched their installed dpkg checksum
entries. The GCC objects also matched byte for byte against the same-version
downloaded `.deb`. Direct glibc binary package downloads returned HTTP 404,
and the snapshot API returned HTTP 403. The glibc attribution therefore uses
local package checksums, source build rules and object contents.

| Input | Incorporation and source match | Terms and maintainer decision |
| --- | --- | --- |
| glibc `Scrt1.o` | Positive `.text`, ABI note and frame rows. The installed object has `_start`, `__abi_tag` and `_IO_stdin_used`. Debian's patched `csu/Makefile` links `start.os`, `abi-note.o` and `init.o` into the PIE start object. Match these to `sysdeps/x86_64/start.S`, the x86 and generic `abi-note.c` sources, and `csu/init.c`. | The start and ABI-note sources carry LGPL-2.1-or-later plus a linking exception. The examined `csu/init.c` header has LGPL-2.1-or-later and no such exception. Its installed symbol does not establish a positive-sized section in the final map. Determine the applicable terms for the retained sections and any required attribution, text or other materials. |
| glibc `crti.o`, `crtn.o` | Both contribute positive-sized `.init` and `.fini` sections. The objects and patched x86-64 `crti.S` and `crtn.S` correspond to the initializer/finalizer fragments. | Both files carry LGPL-2.1-or-later with the file-specific linking grant. Review the originals, `COPYING.LIB` and whether any separately distributed or modified material needs additional treatment. |
| GCC `crtbeginS.o` | Positive `.text`, initializer/finalizer array and data rows. The object names `crtstuff.c`. `libgcc/Makefile.in` builds the S variant from `libgcc/crtstuff.c` with `CRT_BEGIN` and `CRTSTUFFS_O`. | The file names GPL-3.0-or-later plus GCC Runtime Library Exception 3.1. Check the exception's Independent Module, Target Code and Eligible Compilation Process conditions for this build. Review the original GPL and exception terms and candidate contents. |
| GCC `crtendS.o` | Trace input with a zero-sized `.tm_clone_table` map row. No positive-sized contribution identified. The object names `crtstuff.c` and the S rule selects `CRT_END` and `CRTSTUFFS_O`. | Same original source and terms as `crtbeginS.o`. Review separately if later link evidence or delivery scope changes. |

| Exact sources and original terms | SHA-256 |
| --- | --- |
| [Debian glibc 2.41-12+deb13u4 source descriptor](https://deb.debian.org/debian/pool/main/g/glibc/glibc_2.41-12+deb13u4.dsc) | `0915324aa646bb99abfaa9aa6ecb734b30babd28454a3e51f3152912370fbd3e` |
| glibc `COPYING.LIB` | `dc626520dcd53a22f727af3ee42c770e56c97a64fe3adb063799d8ab032fe551` |
| [Debian gcc-14 14.2.0-19 source descriptor](https://deb.debian.org/debian/pool/main/g/gcc-14/gcc-14_14.2.0-19.dsc) | `7db1e202cce66617e9134a662c877a3a773de5b612fd52179815877e0ecfb847` |
| GCC `COPYING3` | `8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903` |
| GCC `COPYING.RUNTIME` | `9d6b43ce4d8de0c878bf16b54d8e7a10d9bd42b75178153e3af6a815bdc90f74` |

The installed object digests are recorded below. Use them to distinguish
the inputs on this host from those on another runner.

| Installed object | SHA-256 |
| --- | --- |
| `Scrt1.o` | `4ca31259aee8415b60fe566c00cecfa5858f1103296b8043f175ccf2489f00ec` |
| `crti.o` | `78acef26a7007f5320c98633376f2903e33895e694fbc2b91d189b38addbca8a` |
| `crtn.o` | `121f2a5f12b13471dd8c7dabe3ff334df08540c270564d1a2b3c47ecbd8d3101` |
| `crtbeginS.o` | `37af2040527c75078f900a29ea4a71b22576aa5c26f1f29af7b5935cebbe571e` |
| `crtendS.o` | `8981687575c10a2e2146947bce387769cbd118f5b8c5dda489f514dc7d2ed4c7` |

## Local replay and release gate

Use the pinned tools and [M2 build procedure](M2-DISTRIBUTION-EVIDENCE.md)
to generate the reference executable. Then run:

```bash
python scripts/link_evidence.py
python -m unittest discover -s tests -v
python scripts/assess_checklist.py
python scripts/decision.py
python scripts/distribution.py package
```

Inspect the reported map and trace using `ar t`, `strings`, `nm --demangle=rust`
and `objdump -t`. Check registered claims against the installed object
digests, the `.dsc` checksums and the extracted sources and original terms.
The program's direct ELF dependencies remain external:
`ld-linux-x86-64.so.2`, `libc.so.6` and `libgcc_s.so.1`.

The 21 Python tests passed. The package command stopped at the pending
binary obligations review and created no archive. The release decision
remains `BLOCKED`, with incomplete checklist and SBOM quality, pending
authorization verification and assurance exporters, and incomplete
independent verification. The maintainer still needs to resolve the
remaining source and delivery scope, select the terms and bind the final
materials to the reviewed inventory.
