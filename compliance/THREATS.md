# Threat review

The maintainer reviews this list at each program review and after material
changes, and records each review in `compliance/records/operations.json`.

| Threat | Treatment | Evidence | Residual risk |
| --- | --- | --- | --- |
| Untrusted input or unexpected behavior | Minimal fixed output, unit and smoke tests | CI test log | Low: the application takes no input |
| Malicious or vulnerable dependency | Locked build, review of dependency changes, RustSec scanning before supply and on the schedule | Cargo.lock, audit log, supply and monitoring records | RustSec covers Cargo crates only, not the toolchain or native inputs |
| CI credential misuse | Ordinary CI has read-only access, and pull requests never receive a write token. Two jobs can write: `ledger`, which runs for `main` pushes and the schedule and appends to the `evidence` branch, and `draft`, which runs only on a manual dispatch from `main` and can create a draft release and attestations | Workflow and repository settings | A compromised workflow change merged to `main` could misuse either write token, which can push to any branch without a ruleset. The `release-review` environment named by `draft` does not exist yet, so no approval gate applies |
| Source or record tampering | `main-supply-gate` requires a pull request and a passing `evaluate` check. `evidence-ledger` blocks deletion and force pushes of the `evidence` branch. Records carry SHA-256 digests | Rulesets, supply records, digest manifest | The maintainer account can change rulesets, and records are not yet signed |
| Monitoring gap | Scheduled scans append monitoring records, and the `monitor` check reports a missing or stale record | Monitoring records, `monitor` check | Scheduled runs depend on GitHub and have not yet been observed |
| License metadata error | Review actual upstream notices and texts before supply | Supply records, release obligations record | Review relies on the maintainer's judgement |
