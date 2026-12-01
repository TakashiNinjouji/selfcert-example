import sys,unittest,json,datetime,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from cra import deadlines,evaluate
from decision import decision
from sbom_quality import check
from export import export
from binary import make_sbom
class Automation(unittest.TestCase):
    def test_cra(self):
        e={'id':'demo','kind':'actively-exploited','awareAt':'2026-12-01T00:00:00Z','fixAvailableAt':'2026-12-03T00:00:00Z'}
        self.assertEqual(deadlines(e)['finalReport'],'2026-12-17T00:00:00+00:00')
        self.assertEqual(evaluate([e],'2026-12-02T01:00:00Z')['events'][0]['status']['earlyWarning'],'OVERDUE')
    def test_incident_calendar(self):
        self.assertEqual(deadlines({'kind':'severe-incident','awareAt':'2027-01-30T00:00:00Z','notifiedAt':'2027-01-31T00:00:00Z'})['finalReport'],'2027-02-28T00:00:00+00:00')
    def test_unknown_anchor(self):
        self.assertIsNone(deadlines({'kind':'actively-exploited','awareAt':'2026-12-01T00:00:00Z'})['finalReport'])
    def test_gate(self):
        rows=[{'id':f'OC-{s}-{i:02}','result':'Passed'} for s,n in [('5230',34),('18974',35)] for i in range(1,n+1)]
        r=decision({'checklist':rows,'technicalResult':'Passed'},{'qualityGate':'PASS'},{'declarationMode':'automatic','releaseApproval':'required'})
        self.assertTrue(r['checklistComplete']);self.assertEqual(r['releaseStatus'],'BLOCKED')
    def test_binary_hashes(self):
        m=json.loads(Path('tests/fixture-metadata.json').read_text()); data=b'fixture'; info={a:hashlib.new(a,data).hexdigest() for a in ['sha256','sha512']};info.update(rustc='fixture',needed=['libc.so.6']);audit={'packages':[{'name':p['name'],'version':p['version']} for p in m['packages']]}
        with tempfile.TemporaryDirectory() as t:
            b=Path(t)/'binary';b.write_bytes(data);d=make_sbom(m,audit,info);self.assertEqual(check(d,m,'build',info,b)['status'],'PASS');b.write_bytes(b'changed');self.assertEqual(check(d,m,'build',info,b)['status'],'FAIL')
    def test_source(self):
        m=json.loads(Path('tests/fixture-metadata.json').read_text());d=export(m);self.assertEqual(check(d,m,'source')['status'],'PASS');d['@graph']=[e for e in d['@graph'] if e.get('name')!=m['packages'][0]['name']];self.assertEqual(check(d,m,'source')['status'],'FAIL')
