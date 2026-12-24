# SPDX-License-Identifier: Apache-2.0
"""Append supply and monitoring records to the evidence branch, and check them.

  python scripts/supply_records.py record --kind supply   # build a record from output/
  python scripts/supply_records.py append --kind supply   # add it to the evidence branch
  python scripts/supply_records.py check                  # add supply and monitor results

Records hold public-safe digests and results only, for passed and failed
evaluations alike. After a passed evaluation, the record also names the
attestation that the `attest` job creates, and copies of the signed files
are stored next to it. This script only adds new files to the evidence branch.
The repository ruleset blocks deleting the branch and rewriting its history;
nothing checks that later commits leave existing records unchanged.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path('output')
BRANCH = 'evidence'
REMOTE_REF = 'refs/remotes/origin/' + BRANCH
SCHEMA = 'selfcert-example/supply-record/v1'
MONITOR_MAX_AGE = dt.timedelta(hours=24)
DIGESTED = ('Cargo.lock', 'cargo-metadata.json', 'sbom-source.spdx.json', 'sbom-binary.spdx.json',
            'development-audit.json', 'audit.log', 'distribution-inventory.json', 'release-monitor.json',
            'gemara-evaluation.json', 'gemara-checklist-evaluation.json', 'readiness.json', 'decision.json',
            'selfcert.cdxa.json')
# Files the attest job always signs. Their digests are in the record's digests.
ATTESTED = ('gemara-checklist-evaluation.json', 'readiness.json', 'selfcert.cdxa.json')
# Gemara documents that the evaluators read or write, signed when present: the
# Policy (L3), the review, technical-check and project-check Evaluation Logs
# (L5), the plugin's Evaluation Log and the comparison of the two evaluators.
GEMARA_INPUTS = ('gemara-policy.json', 'gemara-technical-checks.json', 'gemara-technical-evaluation.json',
                 'gemara-project-checks.json', 'pvtr-checklist-evaluation.json', 'pvtr-parity.json',
                 'pvtr-parity-scenarios.json')
REVIEW_LOGS = 'gemara-reviews-*.json'


def signed_files(out=OUT):
    """The files the attest job signs for this run, in a fixed order."""
    out = Path(out)
    present = [n for n in GEMARA_INPUTS if (out / n).is_file()]
    reviews = sorted(p.name for p in out.glob(REVIEW_LOGS))
    return list(ATTESTED) + present + reviews
PREDICATE_TYPE = 'https://github.com/TakashiNinjouji/selfcert-example/predicates/self-assessment/v1'
SIGNER_WORKFLOW = '.github/workflows/ci.yml'


def git(*args, check=True):
    return subprocess.run(['git', *args], check=check, capture_output=True, text=True).stdout


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def build_record(kind, out=OUT, commit=None, when=None, result=None, lock_digest=None):
    """Describe one supply or monitoring event from the evaluation outputs.

    The record is written whether the evaluation passed or failed. A failed
    run supplies only its diagnostics, so the lockfile digest is taken from
    Git rather than from the outputs.
    """
    commit = commit or os.getenv('GITHUB_SHA') or git('rev-parse', 'HEAD').strip()
    result = result or os.getenv('SELFCERT_EVALUATION_RESULT')
    lock_digest = lock_digest or lockfile_digest
    when = when or now()
    names = list(DIGESTED) + [n for n in signed_files(out) if n not in DIGESTED]
    digests = {name: sha256((out / name).read_bytes()) for name in names if (out / name).is_file()}
    technical = json.loads((out / 'technical-results.json').read_text()) if (out / 'technical-results.json').is_file() else []
    readiness = json.loads((out / 'readiness.json').read_text()) if (out / 'readiness.json').is_file() else {}
    audit = json.loads((out / 'development-audit.json').read_text()) if (out / 'development-audit.json').is_file() else {}
    server, repo, run = os.getenv('GITHUB_SERVER_URL'), os.getenv('GITHUB_REPOSITORY'), os.getenv('GITHUB_RUN_ID')
    record = {
        'schema': SCHEMA,
        'kind': kind,
        'commit': commit,
        'recordedAt': when.isoformat().replace('+00:00', 'Z'),
        'run': {'id': run, 'event': os.getenv('GITHUB_EVENT_NAME'), 'ref': os.getenv('GITHUB_REF'),
                'url': f'{server}/{repo}/actions/runs/{run}' if server and repo and run else None},
        'evaluation': {'result': result},
        'lockfileSha256': lock_digest(commit),
        'digests': digests,
        'technical': [{'id': t['id'], 'exit': t['exit']} for t in technical],
        'advisoryDatabaseCommit': audit.get('advisoryDatabaseCommit'),
        'checklist': {'technicalResult': readiness.get('technicalResult'), 'coverage': readiness.get('coverage'),
                      'pending': readiness.get('pending'), 'status': readiness.get('status')},
    }
    if result == 'success' and all(name in digests for name in ATTESTED):
        record['attestation'] = {
            'signerWorkflow': f'{repo}/{SIGNER_WORKFLOW}' if repo else SIGNER_WORKFLOW,
            'predicateType': PREDICATE_TYPE,
            'subjects': signed_files(out),
            'copies': copies_path(record),
        }
    return record


def record_path(record):
    stamp = record['recordedAt'].replace('-', '').replace(':', '')
    return f"records/{record['kind']}/{stamp}-{record['commit'][:12]}.json"


def copies_path(record):
    """Directory on the evidence branch that holds copies of the signed files."""
    return record_path(record)[:-len('.json')] + '/'


def append(record, workdir, out=OUT):
    """Write the record into a checkout of the evidence branch and push it."""
    workdir = Path(workdir)
    fetched = subprocess.run(['git', 'fetch', '--no-tags', 'origin', f'{BRANCH}:{REMOTE_REF}'],
                             capture_output=True, text=True).returncode == 0
    if fetched:
        git('worktree', 'add', '--detach', str(workdir), REMOTE_REF)
    else:
        git('worktree', 'add', '--detach', str(workdir))
        subprocess.run(['git', '-C', str(workdir), 'checkout', '--orphan', 'ledger'], check=True, capture_output=True)
        subprocess.run(['git', '-C', str(workdir), 'rm', '-rfq', '.'], check=True, capture_output=True)
        (workdir / 'README.md').write_text(
            '# Supply and monitoring records\n\n'
            'Append-only, public-safe records written by the CI workflow on `main`. '
            'Each file describes one supply event or one scheduled scan. '
            'See compliance/PROCEDURES.md on the main branch.\n')
    target = workdir / record_path(record)
    if target.exists():
        raise SystemExit('Record already exists: ' + record_path(record))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=2) + '\n')
    if 'attestation' in record:
        copies = workdir / record['attestation']['copies']
        copies.mkdir()
        for name in record['attestation']['subjects']:
            data = (out / name).read_bytes()
            if sha256(data) != record['digests'][name]:
                raise SystemExit('Signed file changed after the record was built: ' + name)
            (copies / name).write_bytes(data)
    run = lambda *a: subprocess.run(['git', '-C', str(workdir), *a], check=True, capture_output=True, text=True)
    run('add', '-A')
    run('-c', 'user.name=github-actions[bot]',
        '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com',
        'commit', '-q', '-m', f"Record {record['kind']} for {record['commit'][:12]}")
    run('push', 'origin', f'HEAD:refs/heads/{BRANCH}')
    subprocess.run(['git', 'worktree', 'remove', '--force', str(workdir)], capture_output=True)
    return record_path(record)


def ledger_records(ref=REMOTE_REF):
    """Return (records, invalid names) on the fetched evidence branch, or (None, []) if it is absent."""
    if subprocess.run(['git', 'rev-parse', '--verify', '--quiet', ref], capture_output=True).returncode:
        return None, []
    # Records sit at records/<kind>/<name>.json; deeper files are copies of signed outputs.
    names = [n for n in git('ls-tree', '-r', '--name-only', ref, 'records/').splitlines()
             if n.endswith('.json') and n.count('/') == 2]
    records, invalid = [], []
    for name in names:
        try:
            record = json.loads(git('show', f'{ref}:{name}'))
        except (subprocess.CalledProcessError, ValueError):
            invalid.append(name)
            continue
        if not isinstance(record, dict) or record.get('schema') != SCHEMA or record.get('kind') not in ('supply', 'monitor'):
            invalid.append(name)
            continue
        records.append(record)
    return records, invalid


def history_issues(ref=REMOTE_REF):
    """Return (problems, complete) for the history of the fetched evidence branch.

    Every commit may only add files under records/. A commit that modifies,
    deletes or retypes an existing record, or a merge commit, is a problem.
    complete is False when the local history is shallow and earlier commits
    are missing, so that the history cannot be checked.
    """
    commits = git('rev-list', ref).split()
    shallow = Path(git('rev-parse', '--git-path', 'shallow').strip())
    if shallow.is_file() and set(shallow.read_text().split()) & set(commits):
        return [], False
    problems = [f'merge commit {c[:12]}' for c in git('rev-list', '--merges', ref).split()]
    changed = git('log', '--no-renames', '--diff-filter=MDT', '--name-status', '--format=commit %H', ref, '--', 'records/')
    commit = None
    for line in changed.splitlines():
        if line.startswith('commit '):
            commit = line.split()[1]
        elif line.strip():
            status, name = line.split('\t', 1)
            verb = {'M': 'modified', 'D': 'deleted', 'T': 'changed type of'}[status[0]]
            problems.append(f'commit {commit[:12]} {verb} {name}')
    return problems, True


def supplied_head():
    """The main revision that is currently supplied, as seen by this run."""
    event = os.getenv('GITHUB_EVENT_NAME')
    if event == 'push' and os.getenv('GITHUB_REF') == 'refs/heads/main':
        return os.getenv('SELFCERT_BEFORE_SHA')
    if event == 'pull_request':
        return os.getenv('SELFCERT_BASE_SHA')
    if os.getenv('GITHUB_REF') == 'refs/heads/main':
        return os.getenv('GITHUB_SHA')
    try:
        return git('rev-parse', 'refs/remotes/origin/main').strip()
    except subprocess.CalledProcessError:
        return None


def lockfile_digest(commit):
    try:
        return sha256(subprocess.run(['git', 'show', f'{commit}:Cargo.lock'], check=True, capture_output=True).stdout)
    except subprocess.CalledProcessError:
        return None


def passed(record):
    return record.get('evaluation', {}).get('result') == 'success'


def monitoring_run(record):
    """True for a scheduled run, or a manual monitoring run on main."""
    run = record.get('run') or {}
    return run.get('event') == 'schedule' or (
        run.get('event') == 'workflow_dispatch' and run.get('ref') == 'refs/heads/main')


def check(records, head, at, lock_digest=lockfile_digest, invalid=(), history=((), True)):
    """Return the supply and monitor technical results with explanations.

    history is (problems, complete) from history_issues(). Records on a branch
    whose history changed an existing record are not trusted.
    """
    if records is None:
        return [{'id': 'supply', 'exit': 127, 'message': 'Evidence branch not available'},
                {'id': 'monitor', 'exit': 127, 'message': 'Evidence branch not available'}]
    problems, complete = history
    if not complete:
        message = 'History of the evidence branch is incomplete, so append-only use cannot be checked'
        return [{'id': 'supply', 'exit': 127, 'message': message},
                {'id': 'monitor', 'exit': 127, 'message': message}]
    if problems:
        message = 'Evidence branch is not append-only: ' + '; '.join(problems)
        return [{'id': 'supply', 'exit': 1, 'message': message},
                {'id': 'monitor', 'exit': 1, 'message': message}]
    if invalid:
        message = 'Unreadable or unexpected evidence records: ' + ', '.join(sorted(invalid))
        return [{'id': 'supply', 'exit': 1, 'message': message},
                {'id': 'monitor', 'exit': 1, 'message': message}]
    supplies = [r for r in records if r['kind'] == 'supply']
    monitors = [r for r in records if r['kind'] == 'monitor' and monitoring_run(r)]
    if not supplies:
        supply = {'id': 'supply', 'exit': 127, 'message': 'No supply records yet'}
    elif not head:
        supply = {'id': 'supply', 'exit': 127, 'message': 'Supplied main revision could not be determined'}
    else:
        match = [r for r in supplies if r.get('commit') == head]
        expected = lock_digest(head)
        if not match:
            supply = {'id': 'supply', 'exit': 1, 'message': 'No supply record for main revision ' + head[:12]}
        elif expected is None or match[-1].get('lockfileSha256') != expected:
            supply = {'id': 'supply', 'exit': 1, 'message': 'Supply record lockfile digest does not match ' + head[:12]}
        elif not passed(match[-1]):
            result = match[-1].get('evaluation', {}).get('result')
            supply = {'id': 'supply', 'exit': 1,
                      'message': f'Supply record for main revision {head[:12]} shows evaluation result {result}'}
        else:
            supply = {'id': 'supply', 'exit': 0, 'message': 'Supply record covers main revision ' + head[:12]}
    if not monitors:
        monitor = {'id': 'monitor', 'exit': 127,
                   'message': 'No monitoring records from a scheduled run or a manual monitoring run on main'}
    else:
        when = lambda r: dt.datetime.fromisoformat(r['recordedAt'].replace('Z', '+00:00'))
        latest = max(monitors, key=when)
        age = at - when(latest)
        fresh = dt.timedelta(0) <= age <= MONITOR_MAX_AGE
        # The check reports a monitoring gap (no fresh record). It does not require the
        # monitoring run to have passed: that run's own result depends on this check, so a
        # single failure would keep every later run failing. Findings are reported by the
        # audit check of the run that observes them.
        ok = fresh
        state = ('fresh' if fresh else 'stale') + ', evaluation ' + str(latest.get('evaluation', {}).get('result'))
        monitor = {'id': 'monitor', 'exit': 0 if ok else 1,
                   'message': f"Latest monitoring record {when(latest).isoformat()} "
                              f"from {latest['run']['event']} ({state})"}
    return [supply, monitor]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('record', 'append'):
        p = sub.add_parser(name)
        p.add_argument('--kind', choices=('supply', 'monitor'), required=True)
        p.add_argument('--workdir', help='Worktree for the evidence branch (default: a new temporary directory)')
    sub.add_parser('check')
    sub.add_parser('subjects', help='Print the files the attest job signs, one path per line')
    args = parser.parse_args(argv)
    if args.command == 'subjects':
        print('\n'.join('output/' + n for n in signed_files()))
    elif args.command == 'record':
        print(json.dumps(build_record(args.kind), indent=2))
    elif args.command == 'append':
        workdir = args.workdir or Path(tempfile.mkdtemp(prefix='evidence-')) / 'ledger'
        print('appended', append(build_record(args.kind), workdir))
    else:
        subprocess.run(['git', 'fetch', '--no-tags', '--quiet', 'origin', f'{BRANCH}:{REMOTE_REF}'], capture_output=True)
        subprocess.run(['git', 'fetch', '--no-tags', '--quiet', 'origin', 'main:refs/remotes/origin/main'], capture_output=True)
        head = supplied_head()
        if head:
            subprocess.run(['git', 'fetch', '--no-tags', '--quiet', '--depth=1', 'origin', head], capture_output=True)
        records, invalid = ledger_records()
        history = history_issues() if records is not None else ((), True)
        results = check(records, head, now(), invalid=invalid, history=history)
        (OUT / 'supply-check.json').write_text(json.dumps(results, indent=2) + '\n')
        path = OUT / 'technical-results.json'
        technical = [t for t in json.loads(path.read_text()) if t['id'] not in ('supply', 'monitor')]
        path.write_text(json.dumps(technical + [{'id': r['id'], 'exit': r['exit']} for r in results], indent=2) + '\n')
        for r in results:
            print(f"{r['id']}: exit={r['exit']} {r['message']}")


if __name__ == '__main__':
    sys.exit(main())
