# Agent instructions
Keep the Rust example minimal. Preserve Apache-2.0 and REUSE metadata. Never fabricate checklist evidence or affirm conformance on the maintainer's behalf. Keep technical evaluation distinct from human review. Update tests, documentation and evidence mapping when controls change. Never expose private vulnerability reports or credentials.

Read [the engineering handoff](https://github.com/TakashiNinjouji/selfassess-lab/blob/main/DESIGN.md) for the design and
[implementation status](https://github.com/TakashiNinjouji/selfassess-lab/blob/main/IMPLEMENTATION-STATUS.md) for verified progress.
Work in milestone order toward `v0.1.0-poc.1`. Follow the DCO requirements in
[CONTRIBUTING.md](CONTRIBUTING.md). Use only genuine contributor sign-offs.

Use the checked-in Cargo.lock and rust-toolchain.toml. Follow the local setup
in [README.md](README.md). Before reporting CI success, verify the run and
commit in GitHub Actions. Preserve failure diagnostics and enforce the existing
technical, distribution and declaration gates.

## Documentation and experimental progress

For every substantive implementation change:

- Identify the affected experimental milestones and acceptance criteria.
- Update docs/IMPLEMENTATION-STATUS.md using verified implementation and test results.
- Update docs/ROADMAP.md when milestone status changes.
- Update docs/FINDINGS.md when an experiment produces a meaningful observation, limitation, or unresolved technical question.
- Update README.md only when the public-facing project overview or milestone summary requires revision.

Distinguish implementation status from verification status.  
A successful CI run does not by itself establish conformance to a standard.
Do not mark a milestone as experimentally verified without supporting evidence.
Treat identified limitations and unsuccessful experiments as potentially valuable findings.
Keep the documentation technically neutral, concise, and consistent with the experimental purpose of the project.
