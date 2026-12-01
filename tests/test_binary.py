import sys,json,unittest,tempfile,tarfile,hashlib,io
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from binary import make_sbom
from verify_release import verify
class BinaryTests(unittest.TestCase):
    def setUp(self):
        self.m=json.loads(Path('tests/fixture-metadata.json').read_text()); self.h=hashlib.sha256(b'fixture binary').hexdigest(); self.info={'sha256':self.h,'rustc':'fixture','needed':['libc.so.6']}; self.audit={'packages':[{'name':p['name'],'version':p['version'],'kind':'runtime'} for p in self.m['packages']]}
    def test_graph(self):
        g=make_sbom(self.m,self.audit,self.info)['@graph']; b=next(x for x in g if x['type']=='software_Sbom'); f=next(x for x in g if x['type']=='software_File'); self.assertEqual(b['software_sbomType'],['build']); self.assertEqual(b['rootElement'],[f['spdxId']]); self.assertEqual(f['verifiedUsing'][0]['hashValue'],self.h); self.assertTrue(any(x.get('relationshipType')=='hasDynamicLink' for x in g)); self.assertEqual(len({x['spdxId'] for x in g if 'spdxId' in x}),sum('spdxId' in x for x in g))
    def test_verify_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/'binary-info.json').write_text(json.dumps(self.info)); (p/'sbom-binary.spdx.json').write_text(json.dumps(make_sbom(self.m,self.audit,self.info))); payload={'selfcert-example':b'fixture binary','sbom.spdx.json':(p/'sbom-binary.spdx.json').read_bytes()}; payload['SHA256SUMS']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in payload.items()).encode();
            with tarfile.open(p/'selfcert-example-linux-x86_64-gnu.tar.gz','w:gz') as t:
                for k,v in payload.items():
                    m=tarfile.TarInfo('selfcert-example/'+k);m.size=len(v);t.addfile(m,io.BytesIO(v))
            (p/'manifest.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir()})); self.assertEqual(verify(p)['binaryBinding'],'PASS'); (p/'binary-info.json').write_text('{}');
            with self.assertRaises(ValueError): verify(p)
