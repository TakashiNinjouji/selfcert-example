# SPDX-License-Identifier: Apache-2.0
"""Verify a signed evaluation of main from the evidence branch.

  git fetch origin evidence:refs/remotes/origin/evidence
  python scripts/verify_evidence.py --commit <sha>   # full SHA or a prefix of 7 or more hex digits

The script first checks that the history of the evidence branch only adds
records. For the latest record of the commit, it then checks that the
copies of the signed files match the record's digests, then runs gh attestation
verify against the expected repository, workflow and predicate type. It
shows where and from what a result was produced, not that the reviews
behind it are adequate.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from supply_records import (PREDICATE_TYPE, REMOTE_REF, SIGNER_WORKFLOW, history_issues,  # noqa: E402
                            ledger_records, sha256)

REPOSITORY = 'TakashiNinjouji/selfcert-example'


def git_reader(ref):
    def read(path):
        return subprocess.run(['git', 'show', f'{ref}:{path}'], check=True, capture_output=True).stdout
    return read


def resolve_commit(value, records, rev_parse=None):
    """Return the full SHA for a full SHA or a unique prefix of at least 7 hex digits."""
    if not re.fullmatch(r'[0-9a-fA-F]{7,40}', value or ''):
        raise ValueError('Commit must be 7 to 40 hexadecimal digits: ' + str(value))
    value = value.lower()
    if len(value) == 40:
        return value
    candidates = sorted({r['commit'] for r in records or [] if str(r.get('commit', '')).startswith(value)})
    if len(candidates) > 1:
        raise ValueError(f'Commit prefix {value} is ambiguous: ' + ', '.join(candidates))
    if candidates:
        return candidates[0]
    full = (rev_parse or git_rev_parse)(value)
    if full:
        return full
    raise ValueError('No record for commit ' + value)


def git_rev_parse(value):
    result = subprocess.run(['git', 'rev-parse', '--verify', '--quiet', value + '^{commit}'],
                            capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def select(records, commit, kind=None):
    """Return the latest record for the commit that names an attestation."""
    matching = [r for r in records or [] if r.get('commit') == commit and (kind is None or r.get('kind') == kind)]
    if not matching:
        raise ValueError('No record for commit ' + commit)
    signed = [r for r in matching if 'attestation' in r]
    if not signed:
        raise ValueError('Records for this commit name no attestation; they predate signing or the evaluation failed')
    return max(signed, key=lambda r: r['recordedAt'])


def check_copies(record, read, repository=REPOSITORY):
    """Return {name: bytes} after checking the copies against the record's digests."""
    attestation = record['attestation']
    if (attestation.get('predicateType') != PREDICATE_TYPE
            or attestation.get('signerWorkflow') != f'{repository}/{SIGNER_WORKFLOW}'):
        raise ValueError('Record names an unexpected predicate type or signer workflow')
    files = {}
    for name in attestation['subjects']:
        data = read(attestation['copies'] + name)
        if sha256(data) != record['digests'].get(name):
            raise ValueError('Copy does not match the recorded digest: ' + name)
        files[name] = data
    return files


def verify_signatures(record, files, repository=REPOSITORY, run=subprocess.run):
    """Run gh attestation verify for each file and check the signed predicate."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in files.items():
            path = Path(tmp) / name
            path.write_bytes(data)
            result = run(['gh', 'attestation', 'verify', str(path), '--repo', repository,
                          '--signer-workflow', f'{repository}/{SIGNER_WORKFLOW}',
                          '--predicate-type', PREDICATE_TYPE, '--source-ref', 'refs/heads/main',
                          '--format', 'json'], capture_output=True, text=True)
            if result.returncode:
                raise ValueError(f'Signature not verified for {name}: {result.stderr.strip()}')
            predicates = [v['verificationResult']['statement']['predicate'] for v in json.loads(result.stdout)]
            if not any(p.get('commit') == record['commit'] and str(p.get('runId')) == str(record['run']['id'])
                       for p in predicates):
                raise ValueError(f'No signature for {name} names commit {record["commit"][:12]} and its run')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--commit', required=True,
                        help='Commit on main: the full SHA or a unique prefix of at least 7 hex digits')
    parser.add_argument('--kind', choices=('supply', 'monitor'))
    parser.add_argument('--ref', default=REMOTE_REF, help='Fetched evidence branch (default: %(default)s)')
    parser.add_argument('--repository', default=REPOSITORY)
    parser.add_argument('--digests-only', action='store_true', help='Skip gh attestation verify')
    args = parser.parse_args(argv)
    try:
        records, invalid = ledger_records(args.ref)
        if records is None:
            raise ValueError('Evidence branch not found: ' + args.ref)
        problems, complete = history_issues(args.ref)
        if not complete:
            raise ValueError('History of the evidence branch is incomplete; fetch it without --depth')
        if problems:
            raise ValueError('Evidence branch is not append-only: ' + '; '.join(problems))
        print('History of the evidence branch only adds records')
        record = select(records, resolve_commit(args.commit, records), args.kind)
        files = check_copies(record, git_reader(args.ref), args.repository)
        print(f'Digests match for {", ".join(files)} in {record["attestation"]["copies"]}')
        if not args.digests_only:
            verify_signatures(record, files, args.repository)
            print(f'Signatures verified: {args.repository}, {SIGNER_WORKFLOW}, run {record["run"]["id"]}')
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Evidence verification failed: {exc}\n')


if __name__ == '__main__':
    main()
