# M7 independent replay of Q17 evidence

This experiment covers part of A10, A26 and A27. The verifier rereads the
recorded development scan using an independently chosen checkout and
manifest digest. Python and Git suffice for the replay. It performs no
Cargo or RustSec scan and does not obtain a new advisory database.

The verifier checks all files in the evidence bundle against the expected
manifest and compares the bundled `Cargo.lock` with the Git object at the
selected commit. It calls the existing Q17 evidence check with the saved
RustSec bytes and recorded technical audit exit code. The derived evidence
must agree with the scoped check in the saved assessment. The human answer
is copied from that record.

## Producer and verifier

The producer runs the pinned checks and creates a manifest for the
selected evidence files. Start in a trusted checkout of the baseline or
the replay branch with the pinned tools installed.

```bash
python scripts/run_checks.py
python scripts/assess_checklist.py --as-of 2026-12-02
repo=$PWD
work=$(mktemp -d)
mkdir -p "$work/producer/output"
for file in Cargo.lock audit.log development-audit.json technical-results.json readiness.json; do
  cp "output/$file" "$work/producer/output/"
done
(cd "$work/producer" && python "$repo/scripts/manifest.py" create)
sha256sum "$work/producer/output/manifest.json"
```

The verifier obtains the expected commit and manifest digest separately
from the evidence directory. For the local experiment, the manifest
digest was recorded before transfer. A real third party must obtain
both expected values through a trusted channel.

```bash
commit=a311cd39701b9d7e99771530910e4ce931ca9230
expected=9ce55d4da966b40df2b6f68193e6f38e68854604049cc18a7a37f0eb7a6aa93f
git clone --no-local --no-checkout "$repo" "$work/verifier"
git -C "$work/verifier" checkout --detach "$commit"
mkdir "$work/evidence"
cp "$work/producer/output/"* "$work/evidence/"
python "$repo/scripts/replay_q17.py" --checkout "$work/verifier" \
  --evidence "$work/evidence" --commit "$commit" --manifest-sha256 "$expected"
python -m unittest discover -s "$repo/tests" -p 'test_replay_q17.py' -v
```

The example digest is from the recorded run. When regenerating evidence,
use the newly measured digest obtained separately by the verifier.

## Observed results and trust boundary

The producer used `a311cd3` on the pinned toolchain. In a separate local
Git clone with copied evidence and an isolated system Python environment,
the verifier returned manifest `PASS`, Q17 machine replay `PASS` and
scanner status `NO_FINDINGS`. The recorded human answer was `pending`.
The manifest digest and selected Git commit identify the transferred
evidence and its repository subject.

Real replay rejected separate copies with a modified lockfile, audit
output and claimed commit. The 49 Python tests passed, including cases
with recomputed manifests, substituted checkouts and changed assessment
results. The verifier records `NOT_VERIFIED` for signature, workflow
identity and delegation. The local experiment checked integrity and
reproducibility on one executor. Third-party execution, signed
provenance, authorized delegation and integrated release verification
remain open.
