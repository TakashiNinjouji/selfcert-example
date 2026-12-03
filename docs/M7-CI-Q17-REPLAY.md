# M7 replay of the recorded CI Q17 evidence

The push workflow for `ff1eb684be0c2263d4b8525134c704ffa0bc2664`
succeeded. GitHub reported success for both the evidence binding step
and the artifact upload. The existing CI workflow has the inputs
required for Q17 replay: `Cargo.lock`, `audit.log`,
`development-audit.json`, `technical-results.json`, `readiness.json`
and the final `manifest.json`. The checkout and manifest digest remain
independent inputs to the verifier.
[Workflow](../.github/workflows/ci.yml) · [Run 46825489228](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46825489228)

| Check | Observation |
| --- | --- |
| GitHub artifact | `compliance-evidence`, ID `15578370041`, 576126 bytes, listed as unexpired for the same run and commit. |
| ZIP SHA-256 in GitHub metadata | `d6528ae5bb6a6b601f0fe3b4caad6234ebce2c80f32d87d6f43f6d9254a83c1d`. |
| ZIP bytes | Direct downloads from the cloud environment returned HTTP 403. The original browser-downloaded ZIP supplied by the maintainer matched the GitHub SHA-256 and byte count. |
| Inner manifest SHA-256 | `858728cfcf665a516d9fce420319599d68357a47bced4379579ef88a247786f6`. All files in the extracted bundle matched that manifest. |
| CI Q17 replay | A separate GitHub clone at the recorded commit reproduced machine `PASS` and `NO_FINDINGS`. The recorded human answer was `pending`. A different commit and a different manifest digest were both rejected. |
| CDXA from the CI artifact | A projection in a separate directory passed the pinned CycloneDX 1.7 schema and source checks. Its SHA-256 is `d6ec4d61c0a03933704ed7b75647c1214cd4956c20d387e40bda2282f078da37`. |
| Saved local Q17 evidence | The earlier `a311cd3` bundle replayed in a separate Git checkout. Its **inner** manifest SHA-256 is `9ce55d4da966b40df2b6f68193e6f38e68854604049cc18a7a37f0eb7a6aa93f`. Both the manifest and the Q17 check returned `PASS`, the scanner status was `NO_FINDINGS`, and the human answer was `pending`. |
| Trust and retrieval boundary | Both replays used saved scan inputs and performed no new RustSec scan. Signature, workflow identity and delegation were reported as `NOT_VERIFIED`. |

[Artifact 15578370041](https://github.com/TakashiNinjouji/selfcert-example/actions/runs/46825489228/artifacts/15578370041) · [Local replay baseline](M7-Q17-REPLAY.md) · [CDXA schema pins](https://github.com/TakashiNinjouji/selfassess-lab/blob/main/milestones/M6-CDXA-Q17.md)

## Replay from a verifier environment with artifact access

Run from a trusted checkout containing the replay script. The commands
check the GitHub run identity and both digest layers. The expected
repository and commit are selected by the verifier. GitHub metadata
provides an archive integrity reference for this repository and run.
The resulting integrity check does not authenticate a signature,
workflow identity or delegation. When the API download is unavailable in
the verifier environment, use the original ZIP downloaded through the
GitHub artifact page. Set `downloaded_zip` to its absolute path before
running the commands. The same GitHub metadata check applies to either
source.

```bash
set -e
repo=TakashiNinjouji/selfcert-example
run=46825489228
artifact=15578370041
commit=ff1eb684be0c2263d4b8525134c704ffa0bc2664
verifier=$PWD
work=$(mktemp -d)

gh api "repos/$repo/actions/runs/$run" > "$work/run.json"
jq -e --arg commit "$commit" '
  .event == "push" and .head_branch == "main" and
  .head_sha == $commit and .conclusion == "success"
' "$work/run.json"
gh api "repos/$repo/actions/artifacts/$artifact" > "$work/artifact.json"
zip_hash=$(jq -er --arg commit "$commit" --argjson run "$run" '
  select(.name == "compliance-evidence" and .expired == false and
    .workflow_run.id == $run and .workflow_run.head_sha == $commit)
  | .digest | select(test("^sha256:[0-9a-f]{64}$")) | ltrimstr("sha256:")
' "$work/artifact.json")

if [ -n "${downloaded_zip:-}" ]; then
  cp -- "$downloaded_zip" "$work/evidence.zip"
else
  gh api "repos/$repo/actions/artifacts/$artifact/zip" > "$work/evidence.zip"
fi
printf '%s  %s\n' "$zip_hash" "$work/evidence.zip" | sha256sum -c
unzip -q "$work/evidence.zip" -d "$work/evidence"
manifest_hash=$(sha256sum "$work/evidence/manifest.json" | cut -d ' ' -f1)
printf 'Inner manifest SHA-256: %s\n' "$manifest_hash"

git clone --no-checkout "https://github.com/$repo.git" "$work/checkout"
git -C "$work/checkout" checkout --detach "$commit"
python "$verifier/scripts/replay_q17.py" --checkout "$work/checkout" \
  --evidence "$work/evidence" --commit "$commit" --manifest-sha256 "$manifest_hash"
```

For a CDXA projection of the downloaded data, copy `readiness.json`,
`development-audit.json`, `audit.log` and `technical-results.json` to a
separate directory so the original bundle remains intact. Supply the
pinned schema directory from the CDXA experiment to both commands.

```bash
mkdir "$work/cdxa"
for f in readiness.json development-audit.json audit.log technical-results.json; do
  cp "$work/evidence/$f" "$work/cdxa/"
done
python "$verifier/scripts/export_cdxa.py" --schemas "$verifier/.cache/cdxa-1.7" --evidence "$work/cdxa"
python "$verifier/scripts/export_cdxa.py" --schemas "$verifier/.cache/cdxa-1.7" --evidence "$work/cdxa" --check
```
