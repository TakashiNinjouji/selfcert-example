# Agent instructions
Keep the Rust example minimal. Preserve Apache-2.0 and REUSE metadata. Never fabricate checklist evidence or affirm conformance on the maintainer's behalf. Keep technical evaluation distinct from human review. Update tests, documentation and evidence mapping when controls change. Never expose private vulnerability reports or credentials.

Read [the engineering handoff](docs/SELFCERT-HANDOFF.md) for the design and
[implementation status](docs/IMPLEMENTATION-STATUS.md) for verified progress.
Work in milestone order toward `v0.1.0-alpha.1`. Follow the DCO requirements in
[CONTRIBUTING.md](CONTRIBUTING.md). Use only genuine contributor sign-offs.

Use the checked-in Cargo.lock and rust-toolchain.toml. Follow the local setup
in [README.md](README.md). Before reporting CI success, verify the run and
commit in GitHub Actions. Preserve failure diagnostics and enforce the existing
technical, distribution and declaration gates.
