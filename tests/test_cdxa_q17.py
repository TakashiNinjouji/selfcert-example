# SPDX-License-Identifier: Apache-2.0
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from export_cdxa import FILES, project, sha256, validate_projection


class Q17ExportTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name)
        self.scan = {
            'scope': 'development',
            'status': 'PASS',
            'scannerStatus': 'NO_FINDINGS',
            'target': {'commit': 'a' * 40, 'lockSha256': 'b' * 64},
            'auditSha256': sha256(b'audit fixture'),
            'advisoryDatabaseCommit': 'c' * 40,
            'evidenceFiles': FILES,
        }
        self.row = {
            'id': 'OC-18974-17', 'answer': 'pending', 'result': 'Needs Review',
            'review': {'answer': 'pending'}, 'developmentRustSecEvidence': self.scan,
        }
        self.write_readiness()
        (self.output / 'audit.log').write_bytes(b'audit fixture')
        recorded = {**self.scan, 'status': 'NO_FINDINGS', 'auditExit': 0}
        (self.output / 'development-audit.json').write_text(json.dumps(recorded))
        (self.output / 'technical-results.json').write_text('[{"id":"audit","exit":0}]')

    def write_readiness(self):
        (self.output / 'readiness.json').write_text(json.dumps({'checklist': [self.row]}))

    def test_copies_the_canonical_result_and_emits_resolvable_references(self):
        doc = project(self.output)
        validator = Mock()
        validate_projection(doc, self.output, validator)
        validator.validate.assert_called_once_with(doc)
        declarations = doc['declarations']
        claim = declarations['claims'][0]
        self.assertEqual(doc['definitions']['standards'][0]['requirements'][0]['bom-ref'], self.row['id'])
        self.assertEqual(claim['evidence'], [e['bom-ref'] for e in declarations['evidence']])
        self.assertEqual(claim['target'], declarations['targets']['services'][0]['bom-ref'])
        self.assertNotIn('attestations', declarations)
        self.assertNotIn('affirmation', declarations)

    def test_missing_or_swapped_file_is_rejected(self):
        (self.output / 'audit.log').write_bytes(b'wrong report')
        with self.assertRaisesRegex(ValueError, 'contradicts'):
            project(self.output)
        (self.output / 'audit.log').unlink()
        with self.assertRaises(FileNotFoundError):
            project(self.output)

    def test_dangling_reference_and_wrong_evidence_hash_are_rejected(self):
        output = project(self.output)
        for key, value in [('url', 'other.log'), ('hashes', [])]:
            candidate = deepcopy(output)
            candidate['declarations']['claims'][0]['externalReferences'][0][key] = value
            with self.assertRaisesRegex(ValueError, 'projection differs'):
                validate_projection(candidate, self.output, Mock())

    def test_rejects_affirmative_assessment_in_source_and_export(self):
        candidate = project(self.output)
        prop = next(p for p in candidate['properties'] if p['name'].endswith(':human-answer'))
        prop['value'] = 'yes'
        with self.assertRaisesRegex(ValueError, 'projection differs'):
            validate_projection(candidate, self.output, Mock())
        self.row['result'] = 'Passed'
        self.write_readiness()
        with self.assertRaisesRegex(ValueError, 'pending human assessment'):
            project(self.output)
