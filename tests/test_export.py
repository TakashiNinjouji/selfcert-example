import json, pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from export import export
class ExportTest(unittest.TestCase):
    def test_fixture(self):
        d=export(json.loads(pathlib.Path('tests/fixture-metadata.json').read_text()))
        g=d['@graph']; self.assertEqual(sum(x['type']=='software_Package' for x in g),3)
        self.assertEqual(sum(x.get('relationshipType')=='dependsOn' for x in g),2)
        self.assertEqual(sum(x.get('relationshipType')=='hasDeclaredLicense' for x in g),3)
if __name__=='__main__': unittest.main()
