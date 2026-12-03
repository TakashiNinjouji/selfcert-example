# SPDX-License-Identifier: Apache-2.0
"""Tests for the kit's CycloneDX 1.7 attestation export."""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'kit' / 'export'))
sys.path.insert(0, str(REPO / 'kit'))
sys.path.insert(0, str(REPO / 'tests'))
import cdxa  # noqa: E402
import init as kit_init  # noqa: E402
import selfcert  # noqa: E402
from test_kit import TODAY, minimal_project, review_policy  # noqa: E402

COMMIT = 'a' * 40
SCHEMAS = REPO / '.cache' / 'cdxa-1.7'


def export(root, commit=COMMIT, now=None):
    """Evaluate the project at ``root`` as CI would for ``commit`` and return the CDXA document."""
    config = selfcert.load_config(root / 'selfcert.json')
    with mock.patch.dict(os.environ, {'GITHUB_SHA': commit}):
        if now is None:
            selfcert.run(config, TODAY, root=root)
        else:
            with mock.patch.object(selfcert.dt, 'datetime', wraps=dt.datetime) as clock:
                clock.now.return_value = now
                selfcert.run(config, TODAY, root=root)
    config, out, technical = cdxa.load(root / 'selfcert.json')
    return cdxa.project(config, out, technical)


def props(document, prefix):
    return {p['name'][len(prefix):]: p['value'] for p in document['properties'] if p['name'].startswith(prefix)}


class CdxaExport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def validate(self, document):
        if SCHEMAS.is_dir():
            cdxa.validator(SCHEMAS).validate(document)

    def test_minimal_project_exports_all_items_pending(self):
        kit_init.init(self.root, 'demo', 'demo-maintainer')
        doc = export(self.root)
        self.validate(doc)
        declarations = doc['declarations']
        items = [c for c in declarations['claims'] if not c['bom-ref'].startswith('claim:check:')]
        self.assertEqual({c['bom-ref'][6:] for c in items}, selfcert.EXPECTED)
        requirements = [r['bom-ref'] for s in doc['definitions']['standards'] for r in s['requirements']]
        self.assertEqual(sorted(requirements), sorted(selfcert.EXPECTED))
        for item in selfcert.EXPECTED:
            values = props(doc, f'selfcert:item:{item}:')
            self.assertEqual((values['answer'], values['result']), ('pending', 'Needs Review'))
        self.assertEqual(declarations['attestations'][0]['map'], [])
        self.assertNotIn('affirmation', declarations)
        for attestation in declarations['attestations']:
            for entry in attestation['map']:
                self.assertNotIn('conformance', entry)
                self.assertNotIn('confidence', entry)
        self.assertEqual(props(doc, 'selfcert:')['status'], 'NOT_DECLARED')

    def test_passed_item_is_reflected(self):
        minimal_project(self.root)
        item = review_policy(self.root)
        doc = export(self.root)
        self.validate(doc)
        values = props(doc, f'selfcert:item:{item}:')
        self.assertEqual((values['answer'], values['result'], values['reviewer']), ('yes', 'Passed', 'maintainer'))
        self.assertEqual(doc['declarations']['attestations'][0]['map'],
                         [{'requirement': item, 'claims': ['claim:' + item]}])
        claim = next(c for c in doc['declarations']['claims'] if c['bom-ref'] == 'claim:' + item)
        self.assertEqual(claim['reasoning'], 'Reviewed')
        reviews = json.loads((self.root / 'records' / 'reviews.json').read_text())
        self.assertEqual(claim['externalReferences'][0]['hashes'][0]['content'], reviews[0]['evidence'][0]['sha256'])
        evidence = next(e for e in doc['declarations']['evidence'] if e['bom-ref'] == 'evidence:review:' + item)
        self.assertEqual(evidence['reviewer'], {'name': 'maintainer'})

    def test_same_input_gives_same_output(self):
        minimal_project(self.root)
        review_policy(self.root)
        first = export(self.root, now=dt.datetime(2026, 12, 2, 1, tzinfo=dt.timezone.utc))
        second = export(self.root, now=dt.datetime(2026, 12, 2, 9, tzinfo=dt.timezone.utc))
        self.assertEqual(json.dumps(first), json.dumps(second))
        other = export(self.root, commit='b' * 40)
        self.assertNotEqual(first['serialNumber'], other['serialNumber'])

    def test_gating_and_item_only_checks_are_kept_apart(self):
        config = minimal_project(self.root)
        config.update(technicalChecks=['build', 'monitor'], gatingChecks=['build'])
        (self.root / 'selfcert.json').write_text(json.dumps(config))
        mapping = json.loads((self.root / 'mapping.json').read_text())
        mapping[0]['technicalChecks'] = ['build', 'monitor']
        (self.root / 'mapping.json').write_text(json.dumps(mapping))
        (self.root / 'technical.json').write_text('[{"id": "build", "exit": 0}, {"id": "monitor", "exit": 1}]')
        doc = export(self.root)
        self.validate(doc)
        checks = props(doc, 'selfcert:check:')
        self.assertEqual(checks, {'build:role': 'gating', 'build:exit': '0',
                                  'monitor:role': 'item-only', 'monitor:exit': '1'})
        gating, item_only = doc['declarations']['attestations'][1:]
        item = mapping[0]['id']
        self.assertEqual(gating['map'], [{'requirement': item, 'claims': ['claim:check:build']}])
        self.assertEqual(item_only['map'], [{'requirement': item, 'counterClaims': ['claim:check:monitor']}])
        self.assertEqual({a['assessor'] for a in doc['declarations']['attestations'][1:]}, {'assessor:ci'})

    def test_rejects_contradictory_or_unbound_input(self):
        minimal_project(self.root)
        export(self.root)
        config, out, technical = cdxa.load(self.root / 'selfcert.json')
        with self.assertRaisesRegex(ValueError, 'commit'):
            cdxa.project(config, out, technical, commit='b' * 40)
        log = json.loads((out / 'gemara-checklist-evaluation.json').read_text())
        log['evaluations'][0]['result'] = 'Passed'
        (out / 'gemara-checklist-evaluation.json').write_text(json.dumps(log))
        with self.assertRaisesRegex(ValueError, 'contradicts'):
            cdxa.project(config, out, technical)

    def test_kit_requirements_match_the_development_pins(self):
        def pins(path):
            return {line.split('==')[0].lower(): line.strip() for line in path.read_text().splitlines()
                    if '==' in line}
        kit, dev = pins(REPO / 'kit' / 'requirements.txt'), pins(REPO / 'requirements-dev.txt')
        self.assertEqual(kit, {name: dev[name] for name in kit})


if __name__ == '__main__':
    unittest.main()
