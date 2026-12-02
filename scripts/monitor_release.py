# SPDX-License-Identifier: Apache-2.0
"""Observe the latest published release using its commit-bound Cargo.lock."""

import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

GIT_SHA = re.compile(r'[0-9a-f]{40}')
OUTPUT = Path('output/release-monitor.json')


def api(path, *options):
    result = subprocess.run(
        ['gh', 'api', *options, path], check=True, capture_output=True, timeout=60,
    )
    if '--paginate' not in options:
        return json.loads(result.stdout)
    decoder = json.JSONDecoder()
    remaining = result.stdout.decode().lstrip()
    pages = []
    while remaining:
        page, end = decoder.raw_decode(remaining)
        pages.append(page)
        remaining = remaining[end:].lstrip()
    return pages


def latest_release(pages):
    if not isinstance(pages, list) or not pages or not all(isinstance(page, list) for page in pages):
        raise ValueError('Release list was missing or malformed')
    published = []
    for page in pages:
        for release in page:
            if release['draft'] is True:
                continue
            if release['draft'] is not False:
                raise ValueError('Invalid release draft flag')
            stamp = datetime.fromisoformat(release['published_at'])
            if (
                stamp.utcoffset() is None or not isinstance(release['tag_name'], str)
                or not release['tag_name'] or type(release['id']) is not int
            ):
                raise ValueError('Incomplete published release metadata')
            published.append((stamp, release['id'], release))
    return max(published, key=lambda item: item[:2])[2] if published else None


def resolve_commit(fetch, prefix, tag):
    ref = fetch(f'{prefix}/git/ref/tags/{quote(tag, safe="")}')
    if ref['ref'] != 'refs/tags/' + tag:
        raise ValueError('Returned ref did not match the release tag')
    target = ref['object']
    for _ in range(8):
        sha, kind = target['sha'], target['type']
        if not GIT_SHA.fullmatch(sha):
            raise ValueError('Invalid Git object ID')
        if kind == 'commit':
            return sha
        if kind != 'tag':
            break
        annotated = fetch(f'{prefix}/git/tags/{sha}')
        if annotated['sha'] != sha:
            raise ValueError('Returned tag did not match the requested object')
        target = annotated['object']
    raise ValueError('Release tag did not resolve to a commit')


def release_lock(fetch, prefix, commit):
    document = fetch(f'{prefix}/contents/Cargo.lock?ref={commit}')
    if (
        document['type'] != 'file' or document['encoding'] != 'base64'
        or document['path'] != 'Cargo.lock' or not isinstance(document['content'], str)
    ):
        raise ValueError('Missing release lockfile')
    content = base64.b64decode(''.join(document['content'].split()), validate=True)
    blob_header = f'blob {len(content)}\0'.encode()
    if not content or hashlib.sha1(blob_header + content).hexdigest() != document['sha']:
        raise ValueError('Release lockfile blob digest mismatch')
    return content


def cargo_audit(content):
    return subprocess.run(
        ['cargo', 'audit', '--json', '--file', '-'], input=content, capture_output=True, timeout=180,
    )


def audit_observation(result):
    if result.returncode not in (0, 1):
        raise ValueError('Unexpected audit exit status')
    data = json.loads(result.stdout)
    db = data['database']['last-commit']
    vulnerabilities = data['vulnerabilities']
    findings = vulnerabilities['list']
    warnings = data['warnings']
    if (
        not GIT_SHA.fullmatch(db) or not isinstance(findings, list) or not isinstance(warnings, dict)
        or not all(isinstance(items, list) for items in warnings.values())
        or vulnerabilities['count'] != len(findings) or vulnerabilities['found'] is not bool(findings)
    ):
        raise ValueError('Inconsistent audit report')
    advisories = [
        {'id': item['advisory']['id'], 'crate': item['package']['name'], 'version': item['package']['version']}
        for item in findings
    ]
    warning_counts = {name: len(items) for name, items in warnings.items() if items}
    if result.returncode == 1 and not (advisories or warning_counts):
        raise ValueError('Nonzero audit exit without findings')
    return {
        'status': 'FINDINGS' if advisories or warning_counts else 'NO_FINDINGS',
        'advisoryDatabaseCommit': db,
        'auditExit': result.returncode,
        'vulnerabilities': advisories,
        'warningCounts': warning_counts,
    }


def monitor(repository, fetch=api, scan=cargo_audit):
    report = {
        'repository': repository,
        'observedAt': datetime.now(timezone.utc).isoformat(),
        'runId': os.environ.get('GITHUB_RUN_ID'),
        'scheduledCommit': os.environ.get('GITHUB_SHA'),
        'scanner': 'cargo audit --json --file -',
        'target': None,
    }
    prefix = f'repos/{repository}'
    stage = 'list published releases'
    try:
        release = latest_release(fetch(f'{prefix}/releases?per_page=100', '--paginate'))
        if release is None:
            return {**report, 'status': 'NO_TARGET', 'reason': 'No published release'}
        tag = release['tag_name']
        target = {'releaseId': release['id'], 'tag': tag, 'publishedAt': release['published_at']}
        report['target'] = target
        stage = 'resolve release tag'
        commit = resolve_commit(fetch, prefix, tag)
        target['commit'] = commit
        stage = 'read release Cargo.lock'
        content = release_lock(fetch, prefix, commit)
        target['lockSha256'] = hashlib.sha256(content).hexdigest()
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return {**report, 'status': 'METADATA_ERROR', 'reason': f'Could not {stage}'}

    try:
        scan_result = scan(content)
        report['auditExit'] = scan_result.returncode
        return {**report, **audit_observation(scan_result)}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return {**report, 'status': 'SCAN_ERROR', 'reason': 'RustSec did not return a usable audit result'}


def main():
    repository = json.loads(Path('policies/automation.json').read_text())['repository']
    report = monitor(repository)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2) + '\n')
    print(f"Released-revision RustSec observation: {report['status']}")
    return int(report['status'] in ('METADATA_ERROR', 'SCAN_ERROR'))


if __name__ == '__main__':
    raise SystemExit(main())
