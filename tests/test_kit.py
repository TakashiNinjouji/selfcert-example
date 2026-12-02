# SPDX-License-Identifier: Apache-2.0
"""Tests for the reusable kit, independent of the sample project's files."""
import datetime as dt
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'kit' / 'evaluate'))
import catalog  # noqa: E402
sys.path.insert(0, str(REPO / 'kit'))
import init as kit_init  # noqa: E402
import selfcert  # noqa: E402

TODAY = dt.date(2026, 12, 2)


def minimal_project(root):
    """Write the smallest project a kit user could start from."""
    ids = sorted(selfcert.EXPECTED)
    (root / 'records').mkdir()
    (root / 'POLICY.md').write_text('# Policy\n')
    (root / 'mapping.json').write_text(json.dumps([{'id': i} for i in ids]))
    (root / 'records' / 'reviews.json').write_text(json.dumps([{'id': i, 'answer': 'pending'} for i in ids]))
    (root / 'technical.json').write_text('[]')
    (root / 'parameters.json').write_text(json.dumps({'declarationMode': 'manual', 'releaseApproval': 'required'}))
    config = {
        'target': {'id': 'demo', 'name': 'demo'},
        'mapping': 'mapping.json',
        'reviews': 'records/reviews.json',
        'reviewers': ['maintainer'],
        'maxReviewAgeDays': 365,
        'technicalResults': 'technical.json',
        'technicalChecks': [],
        'policyParameters': 'parameters.json',
        'records': {},
        'output': 'output',
    }
    (root / 'selfcert.json').write_text(json.dumps(config))
    return config


def review_policy(root):
    path = root / 'records' / 'reviews.json'
    reviews = json.loads(path.read_text())
    reviews[0].update(answer='yes', reviewer='maintainer', reviewedAt='2026-12-01', rationale='Reviewed',
                      evidence=[{'path': 'POLICY.md',
                                 'sha256': hashlib.sha256((root / 'POLICY.md').read_bytes()).hexdigest()}])
    path.write_text(json.dumps(reviews))
    return reviews[0]['id']


class Kit(unittest.TestCase):
    def test_minimal_project_is_unknown_until_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = minimal_project(root)
            report = selfcert.run(config, TODAY, root=root)
            self.assertEqual(len(report['checklist']), 69)
            self.assertTrue(all(x['result'] == 'Unknown' and x['method'] == 'manual' for x in report['checklist']))
            log = json.loads((root / 'output' / 'gemara-checklist-evaluation.json').read_text())
            self.assertEqual(log['metadata']['type'], 'EvaluationLog')
            self.assertEqual(log['result'], 'Unknown')
            self.assertEqual({e['control']['reference-id'] for e in log['evaluations']}, {selfcert.CATALOG_ID})

    def test_one_review_passes_and_changed_evidence_reverts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = minimal_project(root)
            item = review_policy(root)
            result = lambda: next(x for x in selfcert.run(config, TODAY, root=root)['checklist'] if x['id'] == item)
            self.assertEqual(result()['result'], 'Passed')
            (root / 'POLICY.md').write_text('# Policy, edited after review\n')
            self.assertEqual(result()['result'], 'Unknown')
            self.assertIn('Invalid evidence: Digest mismatch', result()['issues'])

    def test_cli_and_fail_closed_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            minimal_project(root)
            cli = [sys.executable, str(REPO / 'kit' / 'evaluate' / 'selfcert.py')]
            subprocess.run(cli + ['evaluate', '--as-of', TODAY.isoformat()], cwd=root, check=True, capture_output=True)
            out = subprocess.run(cli + ['decide'], cwd=root, check=True, capture_output=True, text=True).stdout
            decision = json.loads(out)
            self.assertEqual(decision['declarationStatus'], 'NOT_DECLARED')
            self.assertEqual(decision['blockers'], ['CHECKLIST_INCOMPLETE'])

    def test_catalog_is_generated_from_guidance(self):
        self.assertEqual(catalog.CATALOG.read_text(), catalog.render())
        controls = json.loads(catalog.CATALOG.read_text())['controls']
        self.assertEqual({c['id'] for c in controls}, selfcert.EXPECTED)

    def test_kit_contains_no_sample_project_paths(self):
        for path in (REPO / 'kit').rglob('*'):
            if path.is_file() and path.suffix in ('.json', '.md', '.py') and path != REPO / 'kit' / 'README.md':
                self.assertNotIn('TakashiNinjouji', path.read_text(), path)
        for folder in ('guidance', 'controls'):
            for path in (REPO / 'kit' / folder).rglob('*.json'):
                self.assertNotIn('compliance/records', path.read_text(), path)

    def test_sample_project_counts(self):
        config = selfcert.load_config(REPO / 'selfcert.json')
        rows = selfcert.load_rows(config, REPO)
        self.assertEqual(sum(r['method'] == 'manual' for r in rows), 55)
        self.assertEqual(sum(r['method'] == 'hybrid' for r in rows), 14)


class Init(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_then_evaluate(self):
        created, skipped = kit_init.init(self.root, 'demo-project', 'demo-maintainer')
        self.assertIn('selfcert.json', created)
        self.assertIn('POLICY.md', created)
        self.assertEqual(skipped, [])
        for path in self.root.rglob('*'):
            if path.is_file():
                self.assertNotIn('{{', path.read_text(), path)
        self.assertIn('demo-maintainer', (self.root / 'POLICY.md').read_text())
        config = selfcert.load_config(self.root / 'selfcert.json')
        report = selfcert.run(config, TODAY, root=self.root)
        self.assertEqual(len(report['checklist']), 69)
        self.assertTrue(all(x['result'] == 'Unknown' for x in report['checklist']))
        self.assertTrue(all(x['method'] == 'manual' for x in report['checklist']))
        evidence = {p for x in report['checklist'] for p in x['candidateEvidence']}
        self.assertTrue(all((self.root / p).is_file() for p in evidence), evidence)

    def test_policy_review_passes_after_init(self):
        kit_init.init(self.root, 'demo-project', 'demo-maintainer')
        path = self.root / 'compliance' / 'records' / 'assessments.json'
        reviews = json.loads(path.read_text())
        entry = next(x for x in reviews if x['id'] == 'OC-5230-01')
        entry.update(answer='yes', reviewer='demo-maintainer', reviewedAt='2026-12-01', rationale='Adopted',
                     evidence=[{'path': 'POLICY.md',
                                'sha256': hashlib.sha256((self.root / 'POLICY.md').read_bytes()).hexdigest()}])
        path.write_text(json.dumps(reviews))
        config = selfcert.load_config(self.root / 'selfcert.json')
        result = next(x for x in selfcert.run(config, TODAY, root=self.root)['checklist'] if x['id'] == 'OC-5230-01')
        self.assertEqual(result['result'], 'Passed')

    def test_init_keeps_existing_files(self):
        (self.root / 'POLICY.md').write_text('# Existing policy\n')
        created, skipped = kit_init.init(self.root, 'demo-project', 'demo-maintainer')
        self.assertIn('POLICY.md', skipped)
        self.assertNotIn('POLICY.md', created)
        self.assertEqual((self.root / 'POLICY.md').read_text(), '# Existing policy\n')

    def test_template_mapping_matches_guidance(self):
        mapping = json.loads((REPO / 'kit' / 'templates' / 'compliance' / 'checklist.json').read_text())
        self.assertEqual({x['id'] for x in mapping}, selfcert.EXPECTED)
        self.assertTrue(all(not x['technicalChecks'] for x in mapping))


if __name__ == '__main__':
    unittest.main()
