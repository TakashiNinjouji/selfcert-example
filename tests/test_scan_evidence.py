# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from assess_checklist import evaluate, load_rows, read
from monitor_release import audit_observation
from scan_evidence import check_evidence, collect_development_audit, sha256

COMMIT = 'a' * 40
LOCK = b'version = 4\n'
LOCK_SHA = sha256(LOCK)


def scan_output(findings=()):
    contents = {
        'database': {'last-commit': 'b' * 40},
        'vulnerabilities': {'found': bool(findings), 'count': len(findings), 'list': list(findings)},
        'warnings': {},
    }
    return subprocess.CompletedProcess([], int(bool(findings)), json.dumps(contents).encode(), b'')


def record_for(result):
    return {
        **audit_observation(result),
        'scope': 'development',
        'target': {'commit': COMMIT, 'lockSha256': LOCK_SHA},
        'auditSha256': sha256(result.stdout),
    }


class ScanEvidenceTest(unittest.TestCase):
    def test_matching_clean_scan(self):
        scan = scan_output()
        report = check_evidence(record_for(scan), scan.stdout, COMMIT, LOCK_SHA, 0)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['scannerStatus'], 'NO_FINDINGS')

    def test_valid_finding_is_evidence_and_does_not_approve_q17_or_q20(self):
        finding = {'advisory': {'id': 'FIXTURE'}, 'package': {'name': 'example', 'version': '1.0.0'}}
        scan = scan_output([finding])
        report = check_evidence(record_for(scan), scan.stdout, COMMIT, LOCK_SHA, 1)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['scannerStatus'], 'FINDINGS')

        rows = load_rows()
        reviews = read('compliance/records/assessments.json')
        technical = [{'id': name, 'exit': int(name == 'audit')}
                     for name in ('reuse', 'build', 'sbom', 'license', 'audit', 'binary')]
        evaluated = {row['id']: row for row in evaluate(rows, reviews, technical, date(2026, 12, 2),
                                                       rustsec_check=report)}
        # A scan with a finding is valid evidence, but the failing audit check keeps Q17 from passing
        # whatever the recorded answer is.
        self.assertNotEqual(evaluated['OC-18974-17']['result'], 'Passed')
        self.assertEqual(evaluated['OC-18974-17']['developmentRustSecEvidence']['status'], 'PASS')
        self.assertNotIn('developmentRustSecEvidence', evaluated['OC-18974-20'])

    def test_rejects_swapped_target_or_modified_output(self):
        scan = scan_output()
        record = record_for(scan)
        for raw, commit, lock, code in [
            (scan.stdout, 'c' * 40, LOCK_SHA, 0),
            (scan.stdout, COMMIT, '0' * 64, 0),
            (scan.stdout + b' ', COMMIT, LOCK_SHA, 0),
            (scan.stdout, COMMIT, LOCK_SHA, 1),
        ]:
            with self.subTest(commit=commit, lock=lock, code=code):
                self.assertEqual(check_evidence(record, raw, commit, lock, code)['status'], 'FAIL')
        self.assertEqual(check_evidence({**record, 'advisoryDatabaseCommit': 'c' * 40},
                                        scan.stdout, COMMIT, LOCK_SHA, 0)['status'], 'FAIL')

    def test_missing_and_wrong_scope(self):
        scan = scan_output()
        record = record_for(scan)
        self.assertEqual(check_evidence(None, scan.stdout, COMMIT, LOCK_SHA, 0)['status'], 'UNKNOWN')
        self.assertEqual(check_evidence(record, None, COMMIT, LOCK_SHA, 0)['status'], 'UNKNOWN')
        self.assertEqual(check_evidence({'scope': 'published-release', 'status': 'NO_TARGET'},
                                        scan.stdout, COMMIT, LOCK_SHA, 0)['status'], 'FAIL')

    def test_collection_retains_metadata_and_scan_failure_diagnostics(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outcome = collect_development_audit(root, root)
            record = json.loads((root / 'development-audit.json').read_text())
            self.assertEqual(record['status'], 'METADATA_ERROR')
            self.assertNotEqual(outcome['exit'], 0)
            self.assertEqual(check_evidence(record, b'', COMMIT, LOCK_SHA, 1)['status'], 'UNKNOWN')
            (root / 'Cargo.lock').write_bytes(LOCK)
            result = subprocess.CompletedProcess([], 1, b'', b'advisory database unavailable')
            with patch('scan_evidence.checkout_commit', return_value=COMMIT), \
                 patch('scan_evidence.cargo_audit', return_value=result) as scanner:
                outcome = collect_development_audit(root, root)
            scanner.assert_called_once_with(LOCK)
            record = json.loads((root / 'development-audit.json').read_text())
            self.assertEqual(record['status'], 'SCAN_ERROR')
            self.assertEqual(outcome['exit'], 1)
            self.assertEqual(check_evidence(record, b'', COMMIT, LOCK_SHA, 1)['status'], 'UNKNOWN')
            self.assertIn(b'advisory database unavailable', (root / 'audit-stderr.log').read_bytes())
