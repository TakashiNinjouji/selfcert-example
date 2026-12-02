# SPDX-License-Identifier: Apache-2.0
"""Replay the Q17 development scan evidence using saved bytes and an independent checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from scan_evidence import AUDIT_LOG, REPORT, check_evidence, checkout_commit, git, sha256

ITEM = 'OC-18974-17'
INPUTS = {AUDIT_LOG, REPORT, 'Cargo.lock', 'technical-results.json', 'readiness.json'}


def read_bundle(directory, manifest_digest):
    manifest_path = directory / 'manifest.json'
    if directory.is_symlink() or manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError('Expected a regular evidence directory and manifest')
    raw = manifest_path.read_bytes()
    if sha256(raw) != manifest_digest:
        raise ValueError('Manifest SHA-256 mismatch')
    manifest = json.loads(raw)
    if not isinstance(manifest, dict) or not INPUTS.issubset(manifest):
        raise ValueError('Manifest missing required Q17 files')
    actual = {}
    inputs = {}
    for path in directory.rglob('*'):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError('Evidence contains a symlink or special file')
        if path.is_dir() or path == manifest_path:
            continue
        key = path.relative_to(directory).as_posix()
        if key in INPUTS:
            inputs[key] = path.read_bytes()
            actual[key] = sha256(inputs[key])
        else:
            with path.open('rb') as stream:
                actual[key] = hashlib.file_digest(stream, 'sha256').hexdigest()
    if manifest != actual:
        raise ValueError('Evidence manifest differs from the files')
    return inputs


def replay(directory, checkout, commit, manifest_digest):
    if not re.fullmatch(r'[0-9a-f]{40}', commit) or not re.fullmatch(r'[0-9a-f]{64}', manifest_digest):
        raise ValueError('Expected a full Git commit and SHA-256 manifest digest')
    data = read_bundle(directory, manifest_digest)
    if checkout_commit(checkout) != commit:
        raise ValueError('Independent checkout is at a different commit')
    expected_lock = git(checkout, 'show', f'{commit}:Cargo.lock')
    if data['Cargo.lock'] != expected_lock:
        raise ValueError('Bundled Cargo.lock does not match the independently selected commit')

    technical = json.loads(data['technical-results.json'])
    audit_exits = [row['exit'] for row in technical if row['id'] == 'audit']
    if len(audit_exits) != 1 or type(audit_exits[0]) is not int:
        raise ValueError('Expected one technical audit exit code')
    scan = check_evidence(json.loads(data[REPORT]), data[AUDIT_LOG], commit, sha256(expected_lock), audit_exits[0])
    if scan['status'] != 'PASS':
        raise ValueError(f'Q17 replay rejected the evidence: {scan["reason"]}')

    readiness = json.loads(data['readiness.json'])
    rows = [row for row in readiness['checklist'] if row['id'] == ITEM]
    if len(rows) != 1 or rows[0].get('developmentRustSecEvidence') != scan:
        raise ValueError('Q17 result differs from the recorded assessment')
    return {
        'requirementId': ITEM,
        'commit': commit,
        'manifestSha256': manifest_digest,
        'manifest': 'PASS',
        'machineReplay': scan,
        'recordedHumanAnswer': rows[0]['answer'],
        'signature': 'NOT_VERIFIED',
        'workflowIdentity': 'NOT_VERIFIED',
        'delegation': 'NOT_VERIFIED',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', required=True, type=Path)
    parser.add_argument('--checkout', required=True, type=Path)
    parser.add_argument('--commit', required=True, help='Independently selected Git commit')
    parser.add_argument('--manifest-sha256', required=True, help='Expected SHA-256 obtained separately from the evidence')
    args = parser.parse_args()
    try:
        result = replay(args.evidence, args.checkout, args.commit, args.manifest_sha256)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Q17 replay failed: {exc}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
