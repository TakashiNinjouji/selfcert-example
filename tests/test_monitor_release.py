# SPDX-License-Identifier: Apache-2.0
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from monitor_release import api, monitor

REPOSITORY = 'owner/repo'
PREFIX = 'repos/' + REPOSITORY
TAG = 'v0.2.0-alpha.1'
COMMIT = '1' * 40
TAG_SHA = '2' * 40
DATABASE = '3' * 40
LOCK = b'version = 4\n'
RELEASES = PREFIX + '/releases?per_page=100'


def released(tag, stamp, identifier=1):
    return {'draft': False, 'tag_name': tag, 'published_at': stamp, 'id': identifier}


def audit_output(exit_code, findings=(), warnings=None):
    output = {
        'database': {'last-commit': DATABASE},
        'vulnerabilities': {'found': bool(findings), 'count': len(findings), 'list': list(findings)},
        'warnings': warnings or {},
    }
    return subprocess.CompletedProcess([], exit_code, json.dumps(output).encode())


class ReleaseMonitorTest(unittest.TestCase):
    def setUp(self):
        self.tag_path = f'{PREFIX}/git/ref/tags/{TAG}'
        self.lock_path = f'{PREFIX}/contents/Cargo.lock?ref={COMMIT}'
        self.responses = {
            RELEASES: [
                [{'draft': True}, released('v0.1.0', '2026-11-29T12:00:00Z')],
                [released(TAG, '2026-12-01T12:00:00Z', 3)],
            ],
            self.tag_path: {'ref': 'refs/tags/' + TAG, 'object': {'type': 'tag', 'sha': TAG_SHA}},
            f'{PREFIX}/git/tags/{TAG_SHA}': {
                'sha': TAG_SHA, 'object': {'type': 'commit', 'sha': COMMIT},
            },
            self.lock_path: {
                'type': 'file', 'encoding': 'base64', 'path': 'Cargo.lock',
                'content': base64.b64encode(LOCK).decode(),
                'sha': hashlib.sha1(f'blob {len(LOCK)}\0'.encode() + LOCK).hexdigest(),
            },
        }

    def fetch(self, path, *options):
        return self.responses[path]

    def test_paginates_on_earlier_gh_versions(self):
        payload = b'[{"draft": true}]\n[{"draft": false}]'
        with patch('monitor_release.subprocess.run', return_value=subprocess.CompletedProcess([], 0, payload)):
            self.assertEqual(api(RELEASES, '--paginate'), [[{'draft': True}], [{'draft': False}]])

    def test_no_published_release_does_not_scan(self):
        scanner = Mock()
        for pages in ([[]], [[{'draft': True}]]):
            self.responses[RELEASES] = pages
            self.assertEqual(monitor(REPOSITORY, self.fetch, scanner)['status'], 'NO_TARGET')
        scanner.assert_not_called()

    def test_resolves_latest_published_prerelease_and_scans_bound_lock(self):
        scanner = Mock(return_value=audit_output(0))
        report = monitor(REPOSITORY, self.fetch, scanner)
        self.assertEqual(report['status'], 'NO_FINDINGS')
        self.assertEqual(report['target']['tag'], TAG)
        self.assertEqual(report['target']['commit'], COMMIT)
        self.assertEqual(report['target']['lockSha256'], hashlib.sha256(LOCK).hexdigest())
        self.assertEqual(report['advisoryDatabaseCommit'], DATABASE)
        scanner.assert_called_once_with(LOCK)

    def test_lightweight_tag_and_audit_findings(self):
        self.responses[self.tag_path]['object'] = {'type': 'commit', 'sha': COMMIT}
        finding = {'advisory': {'id': 'TEST-ADVISORY'}, 'package': {'name': 'example', 'version': '1.0.0'}}
        report = monitor(REPOSITORY, self.fetch, Mock(return_value=audit_output(1, [finding])))
        self.assertEqual(report['status'], 'FINDINGS')
        self.assertEqual(report['vulnerabilities'], [{'id': 'TEST-ADVISORY', 'crate': 'example', 'version': '1.0.0'}])
        warnings = {'notice': [{}]}
        report = monitor(REPOSITORY, self.fetch, Mock(return_value=audit_output(0, warnings=warnings)))
        self.assertEqual(report['status'], 'FINDINGS')
        self.assertEqual(report['warningCounts'], {'notice': 1})

    def test_distinguishes_metadata_errors_and_keeps_known_target_fields(self):
        scanner = Mock()
        report = monitor(REPOSITORY, Mock(side_effect=subprocess.CalledProcessError(1, 'gh')), scanner)
        self.assertEqual(report['status'], 'METADATA_ERROR')
        self.assertEqual(report['reason'], 'Could not list published releases')
        self.responses[self.lock_path]['content'] = base64.b64encode(b'changed').decode()
        report = monitor(REPOSITORY, self.fetch, scanner)
        self.assertEqual(report['status'], 'METADATA_ERROR')
        self.assertEqual(report['target']['commit'], COMMIT)
        self.assertEqual(report['reason'], 'Could not read release Cargo.lock')
        self.responses[self.tag_path]['object'] = {'type': 'tree', 'sha': COMMIT}
        report = monitor(REPOSITORY, self.fetch, scanner)
        self.assertEqual(report['reason'], 'Could not resolve release tag')
        scanner.assert_not_called()

    def test_unusable_audit_and_timeout_are_scan_errors(self):
        results = (
            audit_output(1), audit_output(2),
            subprocess.CompletedProcess([], 0, b'{}'),
            subprocess.CompletedProcess([], 1, b'advisory database unavailable'),
        )
        for result in results:
            with self.subTest(result=result):
                report = monitor(REPOSITORY, self.fetch, Mock(return_value=result))
                self.assertEqual(report['status'], 'SCAN_ERROR')
                self.assertEqual(report['target']['commit'], COMMIT)
        report = monitor(REPOSITORY, self.fetch, Mock(side_effect=subprocess.TimeoutExpired('cargo', 180)))
        self.assertEqual(report['status'], 'SCAN_ERROR')
