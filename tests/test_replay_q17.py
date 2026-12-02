# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from replay_q17 import replay
from scan_evidence import check_evidence, sha256

COMMIT = 'a' * 40
LOCK = b'version = 4\n'
DB = 'b' * 40
AUDIT = json.dumps({
    'database': {'last-commit': DB},
    'vulnerabilities': {'found': False, 'count': 0, 'list': []},
    'warnings': {},
}).encode()


class Q17ReplayTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name)
        self.record = {
            'scope': 'development', 'status': 'NO_FINDINGS',
            'target': {'commit': COMMIT, 'lockSha256': sha256(LOCK)},
            'advisoryDatabaseCommit': DB, 'auditExit': 0, 'auditSha256': sha256(AUDIT),
            'vulnerabilities': [], 'warningCounts': {},
        }
        self.write_record()
        (self.output / 'Cargo.lock').write_bytes(LOCK)
        (self.output / 'audit.log').write_bytes(AUDIT)
        (self.output / 'technical-results.json').write_text('[{"id":"audit","exit":0}]')
        result = check_evidence(self.record, AUDIT, COMMIT, sha256(LOCK), 0)
        (self.output / 'readiness.json').write_text(json.dumps({
            'checklist': [{'id': 'OC-18974-17', 'answer': 'pending', 'developmentRustSecEvidence': result}]
        }))
        self.manifest_digest = self.rehash()
        git = patch('replay_q17.git', return_value=LOCK)
        head = patch('replay_q17.checkout_commit', return_value=COMMIT)
        git.start()
        self.head = head.start()
        self.addCleanup(git.stop)
        self.addCleanup(head.stop)

    def write_record(self):
        (self.output / 'development-audit.json').write_text(json.dumps(self.record))

    def rehash(self):
        manifest = self.output / 'manifest.json'
        manifest.write_text(json.dumps({
            file.name: sha256(file.read_bytes()) for file in self.output.iterdir() if file != manifest
        }))
        return sha256(manifest.read_bytes())

    def run_replay(self, digest=None):
        return replay(self.output, Path('independent-checkout'), COMMIT, digest or self.manifest_digest)

    def test_matches_canonical_result_and_keeps_authority_unverified(self):
        result = self.run_replay()
        self.assertEqual(result['manifest'], 'PASS')
        self.assertEqual(result['machineReplay']['status'], 'PASS')
        self.assertEqual(result['recordedHumanAnswer'], 'pending')
        self.assertEqual(result['signature'], 'NOT_VERIFIED')
        self.assertEqual(result['workflowIdentity'], 'NOT_VERIFIED')
        self.assertEqual(result['delegation'], 'NOT_VERIFIED')

    def test_rejects_modified_lock_even_if_manifest_is_recomputed(self):
        (self.output / 'Cargo.lock').write_bytes(b'changed lock')
        with self.assertRaisesRegex(ValueError, 'manifest differs'):
            self.run_replay()
        with self.assertRaisesRegex(ValueError, 'independently selected commit'):
            self.run_replay(self.rehash())

    def test_rejects_modified_audit_even_if_manifest_is_recomputed(self):
        (self.output / 'audit.log').write_bytes(AUDIT + b' ')
        with self.assertRaisesRegex(ValueError, 'manifest differs'):
            self.run_replay()
        with self.assertRaisesRegex(ValueError, 'Audit output SHA-256'):
            self.run_replay(self.rehash())

    def test_rejects_changed_checkout_or_claimed_commit(self):
        self.head.return_value = 'c' * 40
        with self.assertRaisesRegex(ValueError, 'different commit'):
            self.run_replay()
        self.head.return_value = COMMIT
        self.record['target']['commit'] = 'c' * 40
        self.write_record()
        with self.assertRaisesRegex(ValueError, 'Target commit'):
            self.run_replay(self.rehash())

    def test_rejects_replaced_manifest_anchor_or_changed_assessment(self):
        path = self.output / 'readiness.json'
        data = json.loads(path.read_bytes())
        data['checklist'][0]['developmentRustSecEvidence']['status'] = 'FAIL'
        path.write_text(json.dumps(data))
        digest = self.rehash()
        with self.assertRaisesRegex(ValueError, 'Manifest SHA-256'):
            self.run_replay()
        with self.assertRaisesRegex(ValueError, 'differs from the recorded assessment'):
            self.run_replay(digest)
