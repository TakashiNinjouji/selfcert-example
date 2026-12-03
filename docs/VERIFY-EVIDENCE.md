# Verify a signed evaluation of main

Each push to `main`, each scheduled run and each manual monitoring run on
`main` evaluates the checklist, and the `ledger` job appends a record to
the `evidence` branch. After a passed
evaluation, the `attest` job signs these files with a GitHub artifact
attestation (Sigstore):

- `gemara-checklist-evaluation.json`, `readiness.json` and `selfcert.cdxa.json`, always;
- from records written after 2026-12-03, also the Gemara documents that the
  evaluators read or write: the Policy, the review, technical-check and
  project-check Evaluation Logs, the pvtr-selfassess plugin's Evaluation Log
  and the comparison reports.

Each record lists its signed files in `attestation.subjects`, so the steps
below work for older and newer records alike.

The predicate type is
`https://github.com/TakashiNinjouji/selfcert-example/predicates/self-assessment/v1`.
The predicate holds the commit, the run ID, `declarationStatus` and the
`Passed`, `Failed` and `Unknown` counts for ISO/IEC 5230 and ISO/IEC 18974.

The record names the attestation under `attestation`: the signer
workflow, the predicate type, the signed files and the directory that
holds copies of them. The file digests are in the record's `digests`.

## Steps

Use a recent GitHub CLI whose `gh attestation verify` supports
`--source-ref`, signed in to GitHub.

1. Fetch the evidence branch and find the record for the commit.

   ```bash
   git clone --recurse-submodules https://github.com/TakashiNinjouji/selfcert-example
   cd selfcert-example
   git fetch origin evidence:refs/remotes/origin/evidence
   commit=$(git rev-parse <commit on main>)   # a short hash is enough here
   git ls-tree -r --name-only origin/evidence records/ | grep "${commit:0:12}"
   ```

2. Extract the record and the copies, and compare the digests.

   ```bash
   record=records/supply/<name>.json
   git show "origin/evidence:$record" > record.json
   dir=$(jq -r .attestation.copies record.json)
   for f in $(jq -r '.attestation.subjects[]' record.json); do
     git show "origin/evidence:$dir$f" > "$f"
     test "$(sha256sum "$f" | cut -d' ' -f1)" = "$(jq -r --arg f "$f" '.digests[$f]' record.json)" && echo "match $f"
   done
   ```

3. Verify each signature against the expected repository, workflow and
   predicate type, and check that it names the commit.

   ```bash
   for f in $(jq -r '.attestation.subjects[]' record.json); do
     gh attestation verify "$f" --repo TakashiNinjouji/selfcert-example \
       --signer-workflow TakashiNinjouji/selfcert-example/.github/workflows/ci.yml \
       --predicate-type https://github.com/TakashiNinjouji/selfcert-example/predicates/self-assessment/v1 \
       --source-ref refs/heads/main --format json \
       | jq -e --arg c "$commit" 'any(.[]; .verificationResult.statement.predicate.commit == $c)'
   done
   ```

`python scripts/verify_evidence.py --commit <sha>` runs steps 2 and 3 for
the latest record of the commit. It accepts the full SHA or a prefix of at
least 7 hex digits, rejects a prefix that matches more than one recorded
commit, and compares the signatures with the full SHA. It fails if a copy differs from its
recorded digest, if the record names another signer or predicate type,
or if no verified signature names the commit and run. Use `--latest`
instead of `--commit` for the most recent signed record.

To keep the result as a Gemara v1.6.0 Audit Log, add `--audit-log` and
your name:

```bash
python scripts/verify_evidence.py --latest --audit-log audit.json --auditor "Your Name"
```

The log records each step as a strength, an observation or a finding and
cites the stored copies with their SHA-256 digests. It is written also
when the verification fails. The Audit Log schema is experimental in
Gemara v1.6.0. CI writes such a log with `--digests-only` on each run, but
an audit by the project's own CI is not independent.

## Limits

- A verified signature shows that the files were produced by
  `.github/workflows/ci.yml` in this repository, on `main`, for the stated
  commit, and that they have not changed since. It does not show that the
  maintainer reviews behind the results are adequate, or that the
  checklist is satisfied.
- Records written before signing was added, and records of failed
  evaluations, have no signature.
- The record is written before the `attest` job runs. If signing fails,
  the record still names the attestation, and step 3 fails.
- GitHub started the first scheduled run on 2026-12-02 at 21:41 UTC,
  more than a day after the schedule was added. A maintainer can also
  start the same monitoring by hand with `workflow_dispatch` and
  `monitor: true` on `main`. Its record keeps `run.event` as
  `workflow_dispatch` and `run.ref` as `refs/heads/main`, and is signed
  and verified like any other. Use `--kind monitor` to select it.
- The evidence branch rejects deletion and force pushes, but a new commit
  could still change a stored copy or its record. The script checks the
  branch history first and fails if any commit modified, deleted or
  retyped a file under `records/`. Fetch the branch without `--depth`, or
  the check stops with an incomplete history.
