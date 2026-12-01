# Initial threat review (draft)
| Threat | Treatment | Evidence expected |
|---|---|---|
| Untrusted input / unexpected behavior | Minimal fixed output, unit or smoke test | CI test log |
| Malicious or vulnerable dependency | Locked build, review changes, RustSec scanning | Cargo.lock, audit log, review |
| CI credential misuse | Read-only ordinary CI, no untrusted privileged jobs | Workflow and repository settings |
| Artifact or source tampering | SHA-256 manifest, protected tags and optional signed attestation | Manifest and signature |
| License metadata error | Review actual upstream notices and texts | Release obligations record |
Maintainer must review this draft and record residual risks before a conformance declaration.
