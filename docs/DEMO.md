# Demo walkthrough

A sequence for showing the experiment live, in about five minutes. Each
step was rehearsed on 2026-12-03 against `main` at `c5c7927`. The results
are those of the evaluator, not a claim of conformance.

Prepare once: Python 3, Git and an authenticated `gh` CLI.

```bash
git clone --recurse-submodules https://github.com/TakashiNinjouji/selfcert-example
cd selfcert-example
git fetch origin evidence:refs/remotes/origin/evidence
```

## 1. Current result

Open the [README](../README.md#current-results) and the latest
[CI run on `main`](https://github.com/TakashiNinjouji/selfcert-example/actions/workflows/ci.yml?query=branch%3Amain).
The evaluation reports 67 of 69 items `Passed`. The two completeness
affirmations stay `Needs Review` because declaring conformance is left to the
maintainer, and the decision stays `NOT_DECLARED`.
[Figures and sources](IMPLEMENTATION-STATUS.md#current-figures)

## 2. Records on the evidence branch

Open the [`evidence` branch](https://github.com/TakashiNinjouji/selfcert-example/tree/evidence/records).
Each push to `main` adds a supply record and each scheduled or manual
monitoring run adds a monitoring record, with copies of the signed files.

## 3. Verify a signed evaluation

```bash
python scripts/verify_evidence.py --commit "$(git rev-parse --short origin/main)"
```

The script checks that the branch history only adds records, that the
stored copies match the recorded digests, and that GitHub artifact
attestations sign them for this repository, workflow and commit. Add
`--audit-log audit.json --auditor "Your Name"` to keep the result as a
Gemara Audit Log.

## 4. Detect a changed record

Change one stored copy in a local branch and verify against it. The real
branch is not touched.

```bash
git worktree add -b tampered ../ledger origin/evidence
echo '{}' > "../ledger/$(git ls-tree -r --name-only origin/evidence records/supply | grep '/readiness.json$' | tail -1)"
git -C ../ledger commit -qam "change a record"
python scripts/verify_evidence.py --commit "$(git rev-parse --short origin/main)" --ref tampered --digests-only
```

Expected: `Evidence branch is not append-only: commit … modified records/supply/…/readiness.json`.
Clean up with `git worktree remove --force ../ledger && git branch -D tampered`.

## 5. Add the kit to a new project

```bash
mkdir ../my-project && cd ../my-project
python ../selfcert-example/kit/init.py --target . --project my-project --maintainer my-login
python ../selfcert-example/kit/evaluate/selfcert.py evaluate        # 0 Passed, 69 Needs Review
python ../selfcert-example/kit/review.py record OC-5230-01 --answer yes \
    --reviewer my-login --rationale "Adopted POLICY.md version 1.0"
python ../selfcert-example/kit/evaluate/selfcert.py evaluate        # 1 Passed
echo "edit" >> POLICY.md
python ../selfcert-example/kit/evaluate/selfcert.py evaluate        # back to 0 Passed
```

Editing reviewed evidence returns the item to `Needs Review` until the
maintainer reviews it again.

## 6. Gemara documents

```bash
python ../selfcert-example/kit/evaluate/selfcert.py decide > output/decision.json
python ../selfcert-example/kit/export/gemara.py policy
python ../selfcert-example/kit/export/gemara.py enforcement
ls output   # gemara-checklist-evaluation.json, gemara-policy.json, gemara-enforcement.json
```

The Evaluation Log (L5) is used by the evaluation. The Policy (L3) and
Enforcement Log (L6), with the Guidance Catalog (L1) in the kit, are
reference exports to experimental Gemara v1.6.0 schemas.
[Feedback drafts](GEMARA-FEEDBACK.md)

## Fallback

If the network or `gh` is unavailable, show the
[implementation status](IMPLEMENTATION-STATUS.md#current-figures) and the
recorded CI runs, and run step 3 with `--digests-only`.
