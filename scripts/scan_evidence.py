# SPDX-License-Identifier: Apache-2.0
"""Collect and verify the development RustSec observation used by OpenChain Q17."""
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess

from monitor_release import audit_observation, cargo_audit

REPORT = 'development-audit.json'
AUDIT_LOG = 'audit.log'
SOURCE_SCOPE = 'development'


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.PIPE, timeout=10)


def checkout_commit(root):
    return git(root, 'rev-parse', 'HEAD').decode().strip()


def collect_development_audit(root, output):
    start = datetime.now(timezone.utc).isoformat()
    report = {
        'scope': SOURCE_SCOPE,
        'observedAt': start,
        'runId': os.environ.get('GITHUB_RUN_ID'),
    }
    stdout, stderr, code = b'', b'', 1
    try:
        content = (root / 'Cargo.lock').read_bytes()
        report['target'] = {'commit': checkout_commit(root), 'lockSha256': sha256(content)}
    except (OSError, subprocess.SubprocessError):
        report['status'] = 'METADATA_ERROR'
        stderr = b'Could not identify checkout or read Cargo.lock\n'
    else:
        try:
            result = cargo_audit(content)
            stdout, stderr, code = result.stdout, result.stderr, result.returncode
            report.update(audit_observation(result))
        except subprocess.TimeoutExpired as exc:
            stdout, stderr, code = exc.stdout or b'', exc.stderr or b'', 124
            stderr += b'\nRustSec scan timed out\n'
            report['status'] = 'SCAN_ERROR'
        except OSError:
            code = 127
            stderr = b'Could not start RustSec scanner\n'
            report['status'] = 'SCAN_ERROR'
        except (ValueError, KeyError, TypeError):
            report['status'] = 'SCAN_ERROR'
            # An unusable report cannot establish a successful scan, even with exit zero.
            code = code or 1

    (output / AUDIT_LOG).write_bytes(stdout)
    (output / 'audit-stderr.log').write_bytes(stderr)
    report['auditSha256'] = sha256(stdout)
    (output / REPORT).write_text(json.dumps(report, indent=2) + '\n')
    return {'id': 'audit', 'exit': code, 'start': start, 'end': datetime.now(timezone.utc).isoformat()}


def check_evidence(record, audit_log, commit, lock_sha, technical_exit):
    result = {
        'reference': 'OpenChain ISO/IEC 18974:2023, section 4.1.5, Q17',
        'scope': SOURCE_SCOPE,
        'status': 'UNKNOWN',
        'humanReview': 'Review coverage of supplied software and the sufficiency and operation of the detection method.',
    }
    if not isinstance(record, dict):
        return {**result, 'reason': 'Missing or unreadable development audit record'}
    if record.get('scope') != SOURCE_SCOPE:
        return {**result, 'status': 'FAIL', 'reason': 'Expected development-scoped evidence'}
    status = record.get('status')
    result['scannerStatus'] = status
    if status in ('METADATA_ERROR', 'SCAN_ERROR'):
        return {**result, 'reason': 'No usable observation from the collector'}
    if audit_log is None or commit is None or lock_sha is None or technical_exit is None:
        return {**result, 'reason': 'Missing audit output, checkout binding or technical scan result'}

    expected_target = {'commit': commit, 'lockSha256': lock_sha}
    if record.get('target') != expected_target:
        return {**result, 'status': 'FAIL', 'reason': 'Target commit or Cargo.lock SHA-256 mismatch'}
    if record.get('auditSha256') != sha256(audit_log) or record.get('auditExit') != technical_exit:
        return {**result, 'status': 'FAIL', 'reason': 'Audit output SHA-256 or exit status mismatch'}
    try:
        raw = subprocess.CompletedProcess([], technical_exit, audit_log)
        observed = audit_observation(raw)
    except (ValueError, KeyError, TypeError):
        return {**result, 'status': 'FAIL', 'reason': 'Audit output does not describe a usable RustSec scan'}
    if any(record.get(key) != value for key, value in observed.items()):
        return {**result, 'status': 'FAIL', 'reason': 'Audit result or advisory database commit mismatch'}
    return {
        **result,
        'status': 'PASS',
        'reason': 'Recorded development scan matches the checkout and RustSec output',
        'target': expected_target,
        'advisoryDatabaseCommit': observed['advisoryDatabaseCommit'],
        'auditSha256': record['auditSha256'],
        'evidenceFiles': [REPORT, AUDIT_LOG, 'technical-results.json'],
    }


def review_development_audit(root, output, technical):
    try:
        record = json.loads((output / REPORT).read_bytes())
    except (OSError, ValueError):
        record = None
    try:
        raw = (output / AUDIT_LOG).read_bytes()
        commit = checkout_commit(root)
        lock_sha = sha256(git(root, 'show', f'{commit}:Cargo.lock'))
    except (OSError, subprocess.SubprocessError):
        raw, commit, lock_sha = None, None, None
    technical_exit = next((item['exit'] for item in technical if item['id'] == 'audit'), None)
    return check_evidence(record, raw, commit, lock_sha, technical_exit)
