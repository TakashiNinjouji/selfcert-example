# M6 CycloneDX 1.7 Q17 evidence experiment

This experiment projects the recorded `OC-18974-17` development scan
from `output/readiness.json`. It covers part of A08. The exported claim
concerns the evidence binding for one development scan. The project
program's human assessment remains pending.

## Normative inputs

Use the official CycloneDX specification tag `1.7`, commit
`4b3f59453366e27c8073fd24e98bf21ef8892c8e`. The JSON schema defines
the declarations, claims, targets, standards and evidence used here.
The upstream 1.7 attestation fixture illustrates these objects.
[Official release source](https://github.com/CycloneDX/specification/tree/4b3f59453366e27c8073fd24e98bf21ef8892c8e) · [Official 1.7 schema](https://github.com/CycloneDX/specification/blob/4b3f59453366e27c8073fd24e98bf21ef8892c8e/schema/bom-1.7.schema.json) · [Official 1.7 example](https://github.com/CycloneDX/specification/blob/4b3f59453366e27c8073fd24e98bf21ef8892c8e/tools/src/test/resources/1.7/valid-attestation-1.7.json)

| Schema file | SHA-256 |
| --- | --- |
| `bom-1.7.schema.json` | `df472ef4aaf593904c479293723a1a5c191d6672715c93b3c0b5c318f3914221` |
| `cryptography-defs.schema.json` | `018ea7f78b5208ec647cfd10f669cc9c26aba6aceb79c4da7f9c0ef4c99b60de` |
| `jsf-0.82.schema.json` | `8bae002c25e723db7ee1f26afde680ae1a2b1a8f6b4b4b0fd65dc3becb090aae` |
| `spdx.schema.json` | `54a6288292bc6c90b0d3952f5f939f17436fa76704ffe68a46e5b78539c7cc1b` |

The schema pins and validator are shared with the kit export in
`kit/export/cdxa.py`, which covers all 69 items.
[Kit export mapping](https://github.com/TakashiNinjouji/selfcert-kit/blob/main/export/CDXA.md)

## Field mapping and limits

| Source | CDXA 1.7 output | Meaning or gap |
| --- | --- | --- |
| Q17 local item ID | `definitions.standards[].requirements[].bom-ref` and `selfcert-example:q17:item-id` | The project identifier also appears in the scoped claim. The pinned OpenChain checklist is cited. |
| Recorded development commit and scope | `declarations.targets.services[]`, version-control reference and `selfcert-example:q17:source-commit` | The subject is the development audit workflow at the recorded commit. |
| `developmentRustSecEvidence.status` | Technical claim text and `selfcert-example:q17:machine-result` | A `PASS` describes the evidence binding for this scan. The exporter copies the result from readiness. |
| Checklist answer and overall item result | `selfcert-example:q17:human-answer` and `selfcert-example:q17:checklist-result` | Project properties retain `pending` and `Unknown` separately. There is no native pending-human verdict in the CDXA attestation map. |
| Three Q17 evidence files and canonical readiness | `declarations.evidence[].data[].contents.url` and SHA-256 hashes in claim external references | Relative references resolve alongside the document. The verifier checks the references and digests against the source files. |

The trial omits native requirement-to-claim attestations, assessor identity,
conformance and confidence scores, affirmation and signatures. The source
has no authorized human conclusion, score or signing evidence. Complete
detection coverage and post-release monitoring are outside the development
scan's scope. SPDX 3.1 export and full checklist coverage remain open.

## Local verification

Run from the repository root with the pinned Python and Rust tools.

```bash
python -m pip install -r requirements-dev.txt
mkdir -p .cache/cdxa-1.7
ref=4b3f59453366e27c8073fd24e98bf21ef8892c8e
for f in bom-1.7.schema.json cryptography-defs.schema.json jsf-0.82.schema.json spdx.schema.json; do
  curl -fLsS "https://raw.githubusercontent.com/CycloneDX/specification/$ref/schema/$f" -o ".cache/cdxa-1.7/$f"
done
python -m unittest discover -s tests -v
python scripts/run_checks.py
python scripts/assess_checklist.py --as-of 2026-12-02
python scripts/export_cdxa.py
python scripts/export_cdxa.py --check
```

On `a311cd3`, all six technical checks passed. The actual development
scan with RustSec DB commit `8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`
reported `NO_FINDINGS`, and Q17 preserved `PASS` and `pending`.
`output/experimental-q17.cdxa.json` passed both official schema validation
and comparison against the recorded result and evidence bytes. The schema
rejected a non-string claim target. All 48 Python tests passed, including
missing and mismatched files and references and an improperly finalized
human assessment. The experiment leaves the release gate unchanged.
