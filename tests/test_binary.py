import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path('scripts').resolve()))
from binary import CONTEXT_ONLY, executable_hashes, make_sbom
from sbom_quality import check
from verify_release import verify


class BinaryTests(unittest.TestCase):
    def setUp(self):
        self.metadata = json.loads(Path('tests/fixture-metadata.json').read_text())
        nodes = self.metadata['resolve']['nodes']
        # The direct dependency is normal. Its own dependency is dev-only.
        nodes[0]['deps'] = [{'pkg': 'demo-dependency', 'dep_kinds': [{'kind': None}]}]
        nodes[1]['deps'] = [{'pkg': 'demo-transitive', 'dep_kinds': [{'kind': 'dev'}]}]
        self.data = b'fixture binary'
        self.info = {**executable_hashes(self.data), 'rustc': 'fixture', 'needed': ['libc.so.6']}
        self.audit = {'packages': [
            {'name': 'selfcert-example', 'version': '0.1.0', 'source': 'local',
             'root': True, 'dependencies': [1]},
            {'name': 'fictional-helper', 'version': '0.0.1', 'source': 'local'},
        ]}
        self.sbom = make_sbom(self.metadata, self.audit, self.info)
        self.graph = self.sbom['@graph']
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.binary = self.directory / 'binary'
        self.binary.write_bytes(self.data)

    def report(self):
        return check(self.sbom, self.metadata, 'build', self.info, self.binary, self.audit)

    def test_graph(self):
        result = self.report()
        self.assertEqual(result['status'], 'PASS', result)
        by_name = {node.get('name'): node for node in self.graph}
        self.assertEqual(by_name['fictional-transitive']['comment'], CONTEXT_ONLY)
        executable = by_name['selfcert-example']
        self.assertEqual(executable['type'], 'software_File')
        self.assertTrue(any(
            node.get('relationshipType') == 'hasDynamicLink'
            and node['from'] == executable['spdxId'] and node['to'] == [by_name['libc.so.6']['spdxId']]
            for node in self.graph
        ))

    def test_missing_embedded_package(self):
        self.audit['packages'].pop()
        self.audit['packages'][0]['dependencies'] = []
        with self.assertRaisesRegex(ValueError, 'inventory differs'):
            make_sbom(self.metadata, self.audit, self.info)

    def test_missing_embedded_edge(self):
        self.audit['packages'][0]['dependencies'] = []
        with self.assertRaisesRegex(ValueError, 'edges differ'):
            make_sbom(self.metadata, self.audit, self.info)

    def test_missing_spdx_package_or_edge(self):
        original = self.graph[:]
        for missing in ('package', 'edge'):
            with self.subTest(missing=missing):
                self.graph[:] = [
                    node for node in original if not (
                        node.get('name') == 'fictional-helper' if missing == 'package'
                        else node.get('relationshipType') == 'dependsOn'
                    )
                ]
                result = self.report()
                self.assertEqual(result['status'], 'FAIL')
                self.assertFalse(result['checks']['resolvedPackages' if missing == 'package' else 'dependencyEdges'])

    def test_external_libraries_cannot_be_marked_as_distributed(self):
        link = next(node for node in self.graph if node.get('relationshipType') == 'hasDynamicLink')
        link['relationshipType'] = 'contains'
        self.assertFalse(self.report()['checks']['dynamicLinks'])

    def test_executable_tampering(self):
        self.assertTrue(self.report()['checks']['binaryHashes'])
        self.binary.write_bytes(b'tampered executable')
        self.assertFalse(self.report()['checks']['binaryHashes'])

    def write_archive(self, executable):
        out = self.directory / 'candidate'
        out.mkdir(exist_ok=True)
        sbom = json.dumps(self.sbom).encode()
        (out / 'binary-info.json').write_text(json.dumps(self.info))
        (out / 'sbom-binary.spdx.json').write_bytes(sbom)
        payload = {'selfcert-example': executable, 'sbom.spdx.json': sbom}
        payload['SHA256SUMS'] = ''.join(
            executable_hashes(data)['sha256'] + '  ' + name + '\n'
            for name, data in payload.items()
        ).encode()
        with tarfile.open(out / 'selfcert-example-linux-x86_64-gnu.tar.gz', 'w:gz') as archive:
            for name, data in payload.items():
                member = tarfile.TarInfo('selfcert-example/' + name)
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))
        manifest = {
            file.name: executable_hashes(file.read_bytes())['sha256']
            for file in out.iterdir() if file.name != 'manifest.json'
        }
        (out / 'manifest.json').write_text(json.dumps(manifest))
        return out

    def test_verify_and_tamper(self):
        self.assertEqual(verify(self.write_archive(self.data))['binaryBinding'], 'PASS')
        with self.assertRaisesRegex(ValueError, 'Executable SHA-256/SHA-512 mismatch'):
            verify(self.write_archive(b'tampered executable'))

    def test_archive_sha512_mismatch(self):
        self.info['sha512'] = '0' * 128
        with self.assertRaisesRegex(ValueError, 'Executable SHA-256/SHA-512 mismatch'):
            verify(self.write_archive(self.data))


if __name__ == '__main__':
    unittest.main()
