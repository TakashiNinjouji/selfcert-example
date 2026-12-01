import datetime as dt
import importlib.util
import json
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('assess',Path('scripts/assess_checklist.py'))
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
class Checklist(unittest.TestCase):
    def setUp(self):
        self.rows=a.read('compliance/checklist.json');self.reviews=a.read('compliance/records/assessments.json');self.tech=[{'id':i,'exit':0} for i in ['reuse','build','sbom','license','audit','binary']];self.today=dt.date(2026,12,1)
    def test_all_pending(self):
        r=a.evaluate(self.rows,self.reviews,self.tech,self.today);self.assertEqual(len(r),69);self.assertTrue(all(x['result']=='Unknown' for x in r))
    def test_missing(self):
        with self.assertRaises(ValueError):a.evaluate(self.rows[:-1],self.reviews,self.tech,self.today)
    def test_fake_yes(self):
        self.reviews[0]['answer']='yes';self.assertEqual(a.evaluate(self.rows,self.reviews,self.tech,self.today)[0]['result'],'Unknown')
    def test_negative(self):
        self.reviews[0]['answer']='no';self.assertEqual(a.evaluate(self.rows,self.reviews,self.tech,self.today)[0]['result'],'Failed')
    def test_technical_failure(self):
        self.tech[3]['exit']=1;r=a.evaluate(self.rows,self.reviews,self.tech,self.today);self.assertEqual(next(x for x in r if x['id']=='OC-5230-12')['result'],'Failed')
    def test_digest(self):
        x=self.reviews[0];x.update(answer='yes',reviewer='TakashiNinjouji',reviewedAt='2026-12-01',rationale='Test fixture only',evidence=[{'path':'POLICY.md','sha256':a.digest(Path('POLICY.md'))}]);self.assertEqual(a.evaluate(self.rows,self.reviews,self.tech,self.today)[0]['result'],'Passed');x['evidence'][0]['sha256']='0'*64;self.assertEqual(a.evaluate(self.rows,self.reviews,self.tech,self.today)[0]['result'],'Unknown')
