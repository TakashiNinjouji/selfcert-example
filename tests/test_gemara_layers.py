# SPDX-License-Identifier: Apache-2.0
"""Tests for the Gemara L1, L3 and L6 reference exports."""
import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'kit' / 'evaluate'))
sys.path.insert(0, str(REPO / 'kit' / 'export'))
import catalog  # noqa: E402
import gemara  # noqa: E402
import selfcert  # noqa: E402

TODAY = dt.date(2026, 12, 3)
CONFIG = selfcert.load_config(REPO / 'selfcert.json')


def sample_evaluation(technical_exit=0):
    rows = selfcert.load_rows(CONFIG, REPO)
    reviews = selfcert.read_json(REPO, CONFIG['reviews'])
    technical = [{'id': c, 'exit': technical_exit} for c in CONFIG['technicalChecks']]
    results = selfcert.evaluate(rows, reviews, technical, TODAY, CONFIG, root=REPO,
                                reader=lambda p: selfcert.read_json(REPO, p))
    readiness = selfcert.readiness(results, technical, TODAY, selfcert.gating_checks(CONFIG))
    log = selfcert.evaluation_log(results, CONFIG, '2026-12-03T00:00:00Z')
    parameters = selfcert.read_json(REPO, CONFIG['policyParameters'])
    return rows, reviews, readiness, selfcert.decision(readiness, parameters), log


class GuidanceCatalog(unittest.TestCase):
    def test_control_catalog_is_generated_from_the_guidance_catalog(self):
        self.assertEqual(catalog.CATALOG.read_text(), catalog.render())
        self.assertEqual(catalog.guidance_issues(catalog.read_guidance()), [])

    def test_evaluator_reads_the_control_catalog(self):
        items = catalog.read_checklist()
        self.assertEqual({x['id'] for x in items}, selfcert.EXPECTED)
        self.assertEqual(sum(x['standard'] == '5230' for x in items), 34)
        controls = {c['id']: c for c in json.loads(catalog.CATALOG.read_text())['controls']}
        self.assertTrue(all(x['summary'] == controls[x['id']]['title'] for x in items))

    def test_one_guideline_per_question_in_two_groups(self):
        doc = json.loads(catalog.GUIDANCE_CATALOG.read_text())
        self.assertEqual((doc['metadata']['type'], doc['type']), ('GuidanceCatalog', 'Standard'))
        self.assertEqual({g['id'] for g in doc['guidelines']}, selfcert.EXPECTED)
        groups = {g['id'] for g in doc['groups']}
        self.assertEqual(groups, {'iso-5230', 'iso-18974'})
        self.assertTrue(all(g['group'] in groups for g in doc['guidelines']))
        sources = doc['metadata']['mapping-references']
        self.assertEqual(len(sources), 2)
        self.assertTrue(all('CC0-1.0' in s['description'] and s['url'].startswith('https://') for s in sources))
        self.assertIn('Paraphrased', doc['metadata']['description'])

    def test_controls_link_to_their_guideline(self):
        controls = json.loads(catalog.CATALOG.read_text())
        refs = {r['id'] for r in controls['metadata']['mapping-references']}
        self.assertIn(catalog.GUIDANCE_ID, refs)
        for control in controls['controls']:
            [link] = control['guidelines']
            self.assertEqual(link['reference-id'], catalog.GUIDANCE_ID)
            self.assertEqual(link['entries'], [{'reference-id': control['id']}])


class PolicyExport(unittest.TestCase):
    def setUp(self):
        self.rows, self.reviews, *_ = sample_evaluation()
        self.policy = gemara.build_policy(CONFIG, self.rows, self.reviews, gemara.generic_instructions(), REPO)

    def test_plans_cover_every_requirement_with_review(self):
        plans = self.policy['adherence']['assessment-plans']
        requirements = {r['id'] for c in json.loads(catalog.CATALOG.read_text())['controls']
                        for r in c['assessment-requirements']}
        self.assertEqual({p['requirement-id'] for p in plans}, requirements)
        for plan in plans:
            self.assertEqual(plan['evaluation-methods'][0]['id'], gemara.REVIEW_METHOD)
            self.assertIn('365 days', plan['evidence-requirements'])

    def test_technical_checks_become_automated_methods(self):
        methods = {m['id']: m for m in self.policy['adherence']['evaluation-methods']}
        self.assertEqual(methods['EV-CHECK-REUSE']['required'], True)
        self.assertEqual(methods['EV-CHECK-MONITOR']['required'], False)
        self.assertEqual(methods[gemara.REVIEW_METHOD]['mode'], 'Manual')
        plan = next(p for p in self.policy['adherence']['assessment-plans'] if p['id'] == 'AP-OC-18974-20')
        self.assertEqual([m['id'] for m in plan['evaluation-methods']],
                         [gemara.REVIEW_METHOD, 'EV-CHECK-AUDIT', 'EV-CHECK-MONITOR'])

    def test_project_instructions_are_modifications(self):
        [imported] = self.policy['imports']['catalogs']
        modified = {m['target-id'] for m in imported['assessment-requirement-modifications']}
        changed = {r['id'] + '-01' for r in self.rows if r['instruction'] != gemara.generic_instructions()[r['id']]}
        self.assertEqual(modified, changed)
        self.assertTrue(changed)

    def test_adoption_and_version_come_from_the_records(self):
        self.assertEqual(self.policy['metadata']['version'], '1.0')
        self.assertEqual(self.policy['implementation-plan']['evaluation-timeline']['start'], '2026-12-03T00:00:00+09:00')

    def test_plans_state_the_review_age_and_the_supplements(self):
        for plan in self.policy['adherence']['assessment-plans']:
            self.assertEqual(plan['parameters'], [{
                'id': gemara.MAX_AGE_PARAMETER, 'label': 'Maximum review age in days',
                'description': 'A maintainer review older than this many days does not count',
                'accepted-values': ['365']}])
        refs = {r['id']: r for r in self.policy['metadata']['mapping-references']}
        self.assertEqual(refs[gemara.EVIDENCE_MAPPING_ID]['url'], 'file:compliance/checklist.json')
        self.assertIn(gemara.CONFIG_ID, refs)

    def test_pending_project_has_no_implementation_plan(self):
        reviews = [{'id': r['id'], 'answer': 'pending'} for r in self.rows]
        policy = gemara.build_policy(CONFIG, self.rows, reviews, gemara.generic_instructions(), REPO)
        self.assertNotIn('implementation-plan', policy)


class ReviewLogs(unittest.TestCase):
    def setUp(self):
        self.rows, self.reviews, *_ = sample_evaluation()

    def test_one_log_per_reviewer_with_each_recorded_answer(self):
        logs = gemara.build_review_logs(CONFIG, self.rows, self.reviews, 'abc')
        self.assertEqual(set(logs), {'TakashiNinjouji'})
        log = logs['TakashiNinjouji']
        self.assertEqual(log['metadata']['author'], {'id': 'TakashiNinjouji', 'name': 'TakashiNinjouji', 'type': 'Human'})
        answered = {r['id']: r for r in self.reviews if r['answer'] in ('yes', 'no')}
        self.assertEqual({e['control']['entry-id'] for e in log['evaluations']}, set(answered))
        for entry in log['evaluations']:
            review = answered[entry['control']['entry-id']]
            [assessment] = entry['assessment-logs']
            self.assertEqual(assessment['result'], 'Passed' if review['answer'] == 'yes' else 'Failed')
            self.assertTrue(assessment['start'].startswith(review['reviewedAt'] + 'T00:00:00'))
            self.assertEqual([(e['source']['coordinate'], e['source']['digest']) for e in assessment.get('evidence', [])],
                             [(r['path'], 'sha256:' + r['sha256']) for r in review['evidence']])

    def test_pending_answers_are_not_reviews(self):
        reviews = [{**r, 'answer': 'pending'} for r in self.reviews]
        self.assertEqual(gemara.build_review_logs(CONFIG, self.rows, reviews), {})

    def test_a_no_answer_is_a_failed_review(self):
        reviews = [dict(r) for r in self.reviews]
        reviews[0].update(answer='no', reviewer='other', reviewedAt='2026-12-01')
        logs = gemara.build_review_logs(CONFIG, self.rows, reviews)
        self.assertEqual(logs['other']['result'], 'Failed')
        self.assertNotIn(reviews[0]['id'], {e['control']['entry-id'] for e in logs['TakashiNinjouji']['evaluations']})


class EnforcementExport(unittest.TestCase):
    def build(self, technical_exit=0, decision=None):
        rows, reviews, readiness, computed, log = sample_evaluation(technical_exit)
        policy = gemara.build_policy(CONFIG, rows, reviews, gemara.generic_instructions(), REPO)
        return policy, log, gemara.build_enforcement(CONFIG, decision or computed, log)

    def test_references_resolve(self):
        policy, log, doc = self.build()
        methods = {m['id'] for m in policy['adherence']['enforcement-methods']}
        plans = {p['id'] for p in policy['adherence']['assessment-plans']}
        entries = {e['control']['entry-id'] for e in log['evaluations']}
        refs = {r['id'] for r in doc['metadata']['mapping-references']}
        for action in doc['actions']:
            self.assertIn(action['method']['entry-id'], methods)
            self.assertEqual(action['method']['reference-id'], policy['metadata']['id'])
            for finding in action['justification']['assessments']:
                self.assertIn(finding['plan']['entry-id'], plans)
                self.assertIn(finding['log']['entry-id'], entries)
                self.assertTrue({finding['plan']['reference-id'], finding['log']['reference-id'],
                                 finding['requirement']['reference-id']} <= refs)

    def test_blocked_gates_cite_the_open_items(self):
        _, _, doc = self.build()
        self.assertEqual(doc['disposition'], 'Enforced')
        for action in doc['actions']:
            self.assertEqual(action['disposition'], 'Enforced')
            self.assertEqual({f['log']['entry-id'] for f in action['justification']['assessments']},
                             {'OC-5230-33', 'OC-18974-34'})

    def test_open_gates_cite_only_passed_results(self):
        rows, reviews, readiness, _, log = sample_evaluation()
        passed = {**readiness, 'checklist': [{**x, 'result': 'Passed'} for x in readiness['checklist']]}
        synthetic = {'releaseStatus': 'READY', 'declarationStatus': 'DECLARED', 'blockers': []}
        passed_log = {**log, 'evaluations': [{**e, 'result': 'Passed'} for e in log['evaluations']]}
        doc = gemara.build_enforcement(CONFIG, synthetic, passed_log)
        self.assertEqual(doc['disposition'], 'Clear')
        for action in doc['actions']:
            self.assertEqual(action['disposition'], 'Clear')
            results = {f['result'] for f in action['justification']['assessments']}
            self.assertEqual(results, {'Passed'})

    def test_blocked_without_open_items_cites_all_entries(self):
        rows, reviews, readiness, _, log = sample_evaluation()
        passed = {**readiness, 'checklist': [{**x, 'result': 'Passed'} for x in readiness['checklist']]}
        blocked = {'releaseStatus': 'BLOCKED', 'declarationStatus': 'NOT_DECLARED',
                   'blockers': ['AUTHORIZATION_VERIFICATION_NOT_IMPLEMENTED']}
        passed_log = {**log, 'evaluations': [{**e, 'result': 'Passed'} for e in log['evaluations']]}
        doc = gemara.build_enforcement(CONFIG, blocked, passed_log)
        release = doc['actions'][0]
        self.assertEqual(release['disposition'], 'Enforced')
        self.assertIn('AUTHORIZATION_VERIFICATION_NOT_IMPLEMENTED', release['message'])
        self.assertEqual(len(release['justification']['assessments']), 69)

    def test_cli_writes_both_documents_without_changing_the_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('POLICY.md',):
                (root / name).write_text((REPO / 'kit/examples/minimal' / name).read_text())
            subprocess.run(['cp', '-r', str(REPO / 'kit/examples/minimal/compliance'), str(root)], check=True)
            (root / 'selfcert.json').write_text((REPO / 'kit/examples/minimal/selfcert.json').read_text())
            kit = REPO / 'kit'
            run = lambda *a: subprocess.run([sys.executable, *a], cwd=root, check=True, capture_output=True, text=True)
            run(str(kit / 'evaluate/selfcert.py'), 'evaluate', '--as-of', TODAY.isoformat())
            (root / 'output/decision.json').write_text(run(str(kit / 'evaluate/selfcert.py'), 'decide').stdout)
            before = {p.name: p.read_bytes() for p in (root / 'output').iterdir()}
            run(str(kit / 'export/gemara.py'), 'policy')
            run(str(kit / 'export/gemara.py'), 'enforcement')
            self.assertIn('no recorded reviews', run(str(kit / 'export/gemara.py'), 'reviews').stdout)
            after = {p.name: p.read_bytes() for p in (root / 'output').iterdir()}
            self.assertEqual({k: after[k] for k in before}, before)
            self.assertEqual(set(after) - set(before), {'gemara-policy.json', 'gemara-enforcement.json'})
            # Without technical checks or hooks, the kit writes no check documents.
            self.assertFalse({'gemara-technical-checks.json', 'gemara-technical-evaluation.json',
                              'gemara-project-checks.json'} & set(after))
            doc = json.loads(after['gemara-enforcement.json'])
            self.assertEqual(len(doc['actions'][0]['justification']['assessments']), 69)


class Parity(unittest.TestCase):
    def test_reports_each_differing_item(self):
        sys.path.insert(0, str(REPO / 'kit' / 'evaluate'))
        import parity
        *_, log = sample_evaluation()
        counts, differences = parity.compare(log, log)
        self.assertEqual((sum(counts.values()), differences), (69, []))
        other = json.loads(json.dumps(log))
        other['evaluations'][0]['result'] = 'Failed'
        counts, differences = parity.compare(log, other)
        self.assertEqual(differences, [{'id': other['evaluations'][0]['control']['entry-id'],
                                        'reference': log['evaluations'][0]['result'], 'other': 'Failed'}])
        self.assertEqual(sum(counts.values()), 68)


class CheckLogs(unittest.TestCase):
    def test_sample_writes_technical_and_project_check_logs(self):
        sys.path.insert(0, str(REPO / 'kit' / 'evaluate'))
        import checklogs
        catalog_doc = checklogs.technical_catalog(CONFIG)
        self.assertEqual([c['id'] for c in catalog_doc['controls']],
                         ['CHECK-' + c.upper() for c in CONFIG['technicalChecks']])
        technical = [{'id': c, 'exit': 0} for c in CONFIG['technicalChecks']]
        technical[0]['exit'] = 1
        log = checklogs.technical_log(CONFIG, technical[:-1], 'T')
        results = [e['result'] for e in log['evaluations']]
        self.assertEqual((results[0], results[-1], log['result']), ('Failed', 'Unknown', 'Failed'))
        rows = selfcert.load_rows(CONFIG, REPO)
        checks = {'conditions': {'binaryDistributed': False}, 'items': {'OC-18974-17': ['no scan']},
                  'evidence': {'compliance/records/binary-review.json': ['not approved']}}
        doc = checklogs.project_checks_log(rows, checks, 'T', CONFIG)
        self.assertEqual([(e['control']['entry-id'], e['result']) for e in doc['evaluations']],
                         [('OC-18974-17', 'Unknown')])
        self.assertEqual(doc['evaluations'][0]['assessment-logs'][0]['evidence'][0]['payload'], False)
        hooked = checklogs.project_checks_log(rows, {**checks, 'conditions': {'binaryDistributed': True}}, 'T', CONFIG)
        self.assertIn('Needs Review', {e['result'] for e in hooked['evaluations']})
