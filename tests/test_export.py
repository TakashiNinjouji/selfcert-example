import hashlib, json, pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from export import export
class ExportTest(unittest.TestCase):
    def test_fixture(self):
        d=export(json.loads(pathlib.Path('tests/fixture-metadata.json').read_text()))
        g=d['@graph']; self.assertEqual(sum(x['type']=='software_Package' for x in g),3)
        self.assertEqual(sum(x.get('relationshipType')=='dependsOn' for x in g),2)
        self.assertEqual(sum(x.get('relationshipType')=='hasDeclaredLicense' for x in g),3)
        creation_info = next(node for node in g if node['type'] == 'CreationInfo')
        nodes_by_id = {node['spdxId']: node for node in g if 'spdxId' in node}
        for creator_id in creation_info['createdBy']:
            self.assertEqual(nodes_by_id[creator_id]['type'], 'Organization')
        self.assertTrue(creation_info['createdBy'])
        tool_ids = creation_info['createdUsing']
        self.assertEqual(len(tool_ids), 1)
        tool = nodes_by_id[tool_ids[0]]
        self.assertEqual(tool['type'], 'Tool')
        self.assertEqual(tool['verifiedUsing'][0]['hashValue'],
                         hashlib.sha256(pathlib.Path('scripts/export.py').read_bytes()).hexdigest())
        for relationship in g:
            if relationship.get('relationshipType') == 'hasDeclaredLicense':
                license_node = nodes_by_id[relationship['to'][0]]
                self.assertEqual(license_node['type'], 'simplelicensing_LicenseExpression')
                self.assertTrue(license_node['simplelicensing_licenseExpression'])
if __name__=='__main__': unittest.main()
