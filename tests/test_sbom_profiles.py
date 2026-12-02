# SPDX-License-Identifier: Apache-2.0
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from binary import executable_hashes
from export import generator_tools
from sbom_profiles import SPDX_CONTEXT, evaluate


class ProfileChecksTest(unittest.TestCase):
    def setUp(self):
        self.creation = {
            'type': 'CreationInfo', '@id': '_:ci', 'specVersion': '3.0.1',
            'createdUsing': ['https://example.test/tool'],
        }
        self.bom = {
            'type': 'software_Sbom', 'software_sbomType': ['source'],
            'rootElement': ['https://example.test/executable'],
        }
        self.doc = {
            '@context': SPDX_CONTEXT,
            '@graph': [
                self.creation, self.bom,
                {'type': 'SpdxDocument', 'creationInfo': '_:ci'},
                {'type': 'Tool', 'spdxId': 'https://example.test/tool', **generator_tools('source')['export.py']},
            ],
        }

    def test_source_version_filename_tool_and_context(self):
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')
        for profile in rows.values():
            for name, row in profile.items():
                self.assertEqual(row['status'], 'UNKNOWN' if 'Sha' in name else 'PASS')
                self.assertTrue(row['reference'])

    def test_inconsistent_spdx_declaration(self):
        self.creation['specVersion'] = '3.0.0'
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')
        self.assertEqual(rows['Telco-1.2']['spdxVersion']['status'], 'FAIL')
        self.assertEqual(rows['CISA-2026']['formatVersion']['status'], 'FAIL')
        self.assertEqual(rows['BSI-2.1.0']['formatDeclaration']['status'], 'FAIL')
        self.creation['specVersion'] = '3.0.1'
        del self.doc['@context']
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')
        self.assertEqual(rows['Telco-1.2']['spdxVersion']['status'], 'FAIL')

    def test_missing_tool_link_and_wrong_file_and_phase(self):
        del self.creation['createdUsing']
        rows = evaluate(self.doc, 'build', 'sbom.txt')
        self.assertEqual(rows['Telco-1.2']['toolNameLink']['status'], 'FAIL')
        self.assertEqual(rows['Telco-1.2']['filenameSuffix']['status'], 'FAIL')
        self.assertEqual(rows['CISA-2026']['generationContextField']['status'], 'FAIL')

    def test_generator_link_and_version_must_match_the_exporter(self):
        tool = self.doc['@graph'][-1]
        self.creation['createdUsing'] = ['https://example.test/missing']
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')['Telco-1.2']
        self.assertEqual(rows['toolNameLink']['status'], 'FAIL')
        self.assertEqual(rows['toolVersion']['status'], 'FAIL')

        self.creation['createdUsing'] = [tool['spdxId']]
        original_hash = tool.pop('verifiedUsing')
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')['Telco-1.2']
        self.assertEqual(rows['toolNameLink']['status'], 'PASS')
        self.assertEqual(rows['toolVersion']['status'], 'FAIL')

        tool['verifiedUsing'] = original_hash
        tool['verifiedUsing'][0]['hashValue'] = '0' * 64
        rows = evaluate(self.doc, 'source', 'sbom.spdx.json')['Telco-1.2']
        self.assertEqual(rows['toolVersion']['status'], 'FAIL')

    def test_executable_hashes_match_or_identify_failure(self):
        original = b'example bytes'
        self.bom['software_sbomType'] = ['build']
        hashes = [
            {'type': 'Hash', 'algorithm': name, 'hashValue': value}
            for name, value in executable_hashes(original).items()
        ]
        self.doc['@graph'].append({
            'type': 'software_File', 'spdxId': self.bom['rootElement'][0],
            'name': 'selfcert-example', 'verifiedUsing': hashes,
        })
        with TemporaryDirectory() as tmp:
            executable = Path(tmp) / 'selfcert-example'

            def statuses():
                rows = evaluate(self.doc, 'build', 'sbom.spdx.json', executable)
                self.assertEqual(rows['CISA-2026']['generationContextField']['status'], 'PASS')
                return (
                    rows['CISA-2026']['primaryExecutableSha256']['status'],
                    rows['BSI-2.1.0']['primaryDeployableFileSha512']['status'],
                )

            self.assertEqual(statuses(), ('UNKNOWN', 'UNKNOWN'))
            executable.write_bytes(original)
            self.assertEqual(statuses(), ('PASS', 'PASS'))
            executable.write_bytes(b'changed bytes')
            self.assertEqual(statuses(), ('FAIL', 'FAIL'))
            executable.write_bytes(original)
            self.bom['rootElement'] = ['https://example.test/other-file']
            self.assertEqual(statuses(), ('FAIL', 'FAIL'))
            self.bom['rootElement'] = [self.doc['@graph'][-1]['spdxId']]
            hashes.pop(0)
            self.assertEqual(statuses(), ('FAIL', 'PASS'))
