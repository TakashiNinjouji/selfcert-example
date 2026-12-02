# SPDX-License-Identifier: Apache-2.0
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from binary import executable_hashes, make_sbom
from export import CRATES_IO, export
from sbom_profiles import cargo_rules
from sbom_quality import check


class CargoProfileRulesTest(unittest.TestCase):
    def test_registry_identifiers_and_directed_edges_for_both_exports(self):
        metadata = json.loads(Path('tests/fixture-metadata.json').read_text())
        metadata['packages'][1]['source'] = CRATES_IO
        nodes = metadata['resolve']['nodes']
        nodes[0]['deps'] = [{'pkg': 'demo-dependency', 'dep_kinds': [{'kind': None}]}]
        nodes[1]['deps'] = [{'pkg': 'demo-transitive', 'dep_kinds': [{'kind': 'dev'}]}]
        info = {**executable_hashes(b'fixture'), 'rustc': 'fixture', 'needed': ['libc.so.6']}
        audit = {'packages': [
            {'name': 'selfcert-example', 'version': '0.1.0', 'source': 'local',
             'root': True, 'dependencies': [1]},
            {'name': 'fictional-helper', 'version': '0.0.1', 'source': 'crates.io'},
        ]}

        with TemporaryDirectory() as directory:
            executable = Path(directory) / 'selfcert-example'
            executable.write_bytes(b'fixture')
            for kind, doc in [('source', export(metadata)), ('build', make_sbom(metadata, audit, info))]:
                def statuses(candidate, *, locked=True, registry=True):
                    checks = check(candidate, metadata, kind, info, executable, audit)['checks']
                    profiles = cargo_rules(checks, locked, registry)
                    return {
                        tuple(rules[name]['status'] for name in ('registryCargoPurls', 'resolvedCargoDependencies'))
                        for rules in profiles.values()
                    }

                self.assertEqual(statuses(doc), {('PASS', 'PASS')})
                self.assertEqual(statuses(doc, locked=False), {('FAIL', 'FAIL')})
                self.assertEqual(statuses(doc, registry=False), {('UNKNOWN', 'PASS')})
                purl_node = lambda candidate: next(
                    node for node in candidate['@graph'] if node.get('name') == 'fictional-helper'
                )
                missing_purl = deepcopy(doc)
                del purl_node(missing_purl)['software_packageUrl']
                self.assertEqual(statuses(missing_purl), {('FAIL', 'PASS')})
                wrong_purl = deepcopy(doc)
                purl_node(wrong_purl)['software_packageUrl'] = 'pkg:cargo/fictional-helper@9.0.0'
                self.assertEqual(statuses(wrong_purl), {('FAIL', 'PASS')})
                wrong_edge = deepcopy(doc)
                root = next(node for node in wrong_edge['@graph']
                            if node.get('name') == 'selfcert-example' and node['type'] == 'software_Package')
                edge = next(node for node in wrong_edge['@graph']
                            if node.get('relationshipType') == 'dependsOn' and node['from'] == root['spdxId'])
                edge['from'], edge['to'] = edge['to'][0], [edge['from']]
                self.assertEqual(statuses(wrong_edge), {('PASS', 'FAIL')})
                wrong_edge['@graph'].remove(edge)
                self.assertEqual(statuses(wrong_edge), {('PASS', 'FAIL')})
