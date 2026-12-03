# SPDX-License-Identifier: Apache-2.0
"""Tests for the SBOM quality, threat and audit documents in Gemara form."""
import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import gemara_sbom  # noqa: E402
import gemara_threats  # noqa: E402
import verify_evidence  # noqa: E402

STAMP = '2026-12-03T00:00:00+00:00'
TARGET = {'id': 'selfcert-example', 'name': 'selfcert-example', 'type': 'Software', 'version': 'local'}


def quality(status='PASS', consistency='PASS'):
    rules = gemara_sbom.selected_rules()
    return {
        'localConsistency': {label: {'status': consistency, 'checks': {'uniqueIds': consistency == 'PASS'}}
                             for label in gemara_sbom.LABELS},
        'profiles': {profile: {'source': 'UNKNOWN', 'binary': 'UNKNOWN', 'reason': 'Selected checks only.',
                               'checks': {label: {rule: {'reference': ref, 'status': status, 'detail': 'd'}
                                                  for rule, ref in names.items()}
                                          for label in gemara_sbom.LABELS}}
                     for profile, names in rules.items()},
        'qualityGate': 'NOT_READY',
    }


class SbomQuality(unittest.TestCase):
    def test_committed_catalog_is_current_and_covers_every_rule(self):
        self.assertEqual(gemara_sbom.CATALOG.read_text(), gemara_sbom.render_catalog())
        catalog = json.loads(gemara_sbom.render_catalog())
        requirements = {r['id'] for c in catalog['controls'] for r in c['assessment-requirements']}
        for profile, rules in gemara_sbom.selected_rules().items():
            for rule in rules:
                self.assertIn(f'{gemara_sbom.control_id(profile)}.{rule}', requirements)
        refs = {r['id'] for r in catalog['metadata']['mapping-references']}
        for control in catalog['controls']:
            for link in control.get('guidelines', []):
                self.assertIn(link['reference-id'], refs)

    def test_passing_rules_leave_profiles_unknown(self):
        log = gemara_sbom.build_log(quality(), TARGET, STAMP)
        results = {e['control']['entry-id']: e['result'] for e in log['evaluations']}
        self.assertEqual(results.pop(gemara_sbom.CONSISTENCY), 'Passed')
        self.assertEqual(set(results.values()), {'Unknown'})
        self.assertEqual(log['result'], 'Unknown')

    def test_failed_rule_or_consistency_error_fails(self):
        log = gemara_sbom.build_log(quality(status='FAIL'), TARGET, STAMP)
        self.assertTrue(all(e['result'] == 'Failed' for e in log['evaluations'][1:]))
        log = gemara_sbom.build_log(quality(consistency='ERROR'), TARGET, STAMP)
        self.assertEqual(log['evaluations'][0]['result'], 'Failed')
        self.assertEqual(log['result'], 'Failed')

    def test_log_entries_name_catalog_requirements(self):
        catalog = json.loads(gemara_sbom.render_catalog())
        requirements = {r['id'] for c in catalog['controls'] for r in c['assessment-requirements']}
        controls = {c['id'] for c in catalog['controls']}
        log = gemara_sbom.build_log(quality(), TARGET, STAMP)
        for evaluation in log['evaluations']:
            self.assertIn(evaluation['control']['entry-id'], controls)
            for entry in evaluation['assessment-logs']:
                self.assertIn(entry['requirement']['entry-id'], requirements)

    def test_empty_report_is_unknown(self):
        log = gemara_sbom.build_log({}, TARGET, STAMP)
        self.assertTrue(all(e['result'] == 'Unknown' for e in log['evaluations']))


class Threats(unittest.TestCase):
    def test_committed_catalogs_are_current(self):
        for path, text in gemara_threats.render().items():
            self.assertEqual(path.read_text(), text, path)

    def test_one_threat_per_row_with_known_capabilities(self):
        capabilities, threats = gemara_threats.build(gemara_threats.THREATS.read_text())
        rows = gemara_threats.table_rows(gemara_threats.THREATS.read_text())
        self.assertEqual([t['title'] for t in threats['threats']], [r['Threat'] for r in rows])
        known = {c['id'] for c in capabilities['capabilities']}
        for threat in threats['threats']:
            for link in threat['capabilities']:
                self.assertEqual(link['reference-id'], gemara_threats.CAPABILITIES_ID)
                self.assertTrue({e['reference-id'] for e in link['entries']} <= known)

    def test_technical_controls_link_existing_threats(self):
        catalog = json.loads(gemara_threats.TECHNICAL_CATALOG.read_text())
        _, threats = gemara_threats.build(gemara_threats.THREATS.read_text())
        linked = gemara_threats.linked_threats(catalog)
        self.assertTrue(linked)
        self.assertTrue(linked <= {t['id'] for t in threats['threats']})

    def test_new_or_renamed_threat_needs_an_assignment(self):
        text = gemara_threats.THREATS.read_text().replace('Monitoring gap', 'Monitoring outage')
        with self.assertRaises(ValueError):
            gemara_threats.build(text)


class AuditLog(unittest.TestCase):
    RECORD = {'commit': 'a' * 40, 'recordedAt': '2026-12-03T00:00:00Z', 'kind': 'supply',
              'attestation': {'subjects': ['gemara-checklist-evaluation.json', 'readiness.json'],
                              'copies': 'records/supply/x/'},
              'digests': {'gemara-checklist-evaluation.json': 'b' * 64, 'readiness.json': 'c' * 64}}

    def test_passed_run_cites_digests_against_declared_criteria(self):
        outcomes = [('history', 'Strength', 'ok'), ('digests', 'Strength', 'ok'), ('signatures', 'Strength', 'ok')]
        log = verify_evidence.audit_log(outcomes, self.RECORD, 'o/r', 'Example Auditor', STAMP)
        self.assertEqual(log['summary'], 'All checked steps passed')
        self.assertEqual(log['metadata']['author']['type'], 'Human')
        criteria = {c['reference-id'] for c in log['criteria']}
        refs = {r['id'] for r in log['metadata']['mapping-references']}
        for result in log['results']:
            self.assertIn(result['criteria-reference']['reference-id'], criteria)
            for evidence in result.get('evidence', []):
                self.assertIn(evidence['source']['reference-id'], refs)
                self.assertRegex(evidence['source']['digest'], r'^sha256:[0-9a-f]{64}$')
        self.assertNotIn('evidence', log['results'][0])

    def test_failed_run_records_a_finding(self):
        outcomes = [('history', 'Finding', 'Evidence branch is not append-only')]
        log = verify_evidence.audit_log(outcomes, None, 'o/r', 'ci', STAMP)
        self.assertTrue(log['summary'].startswith('Verification failed'))
        self.assertEqual(log['metadata']['author']['type'], 'Software')
        self.assertEqual(log['results'][0]['type'], 'Finding')
        self.assertTrue(re.fullmatch(r'SELFCERT-AUDIT-\w+', log['metadata']['id']))

    def test_latest_signed_record(self):
        older = {**self.RECORD, 'recordedAt': '2026-12-02T00:00:00Z'}
        unsigned = {k: v for k, v in self.RECORD.items() if k != 'attestation'}
        unsigned['recordedAt'] = '2026-12-04T00:00:00Z'
        self.assertIs(verify_evidence.latest_signed([older, self.RECORD, unsigned]), self.RECORD)
        with self.assertRaises(ValueError):
            verify_evidence.latest_signed([unsigned])
