import json, subprocess, pathlib, os, sys, datetime, hashlib
from scan_evidence import collect_development_audit

P=pathlib.Path('output'); P.mkdir(exist_ok=True)
def dump(n,obj): (P/n).write_text(json.dumps(obj,indent=2)+'\n')
def run(name,cmd):
    start=datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        code=r.returncode; text=r.stdout
    except OSError as e: code=127; text=str(e)
    (P/(name+'.log')).write_text(text)
    return {'id':name,'exit':code,'start':start,'end':datetime.datetime.now(datetime.timezone.utc).isoformat()}
checks=[]
checks.append(run('reuse',['reuse','lint']))
checks.append(run('build', ['bash', '-ec',
    'cargo build --locked --target x86_64-unknown-linux-gnu && '
    'cargo test --locked --target x86_64-unknown-linux-gnu && '
    'test "$(target/x86_64-unknown-linux-gnu/debug/selfcert-example)" = \'{"message":"Hello, world!"}\'']))
checks.append(run('sbom',['bash','-ec','cargo metadata --locked --format-version 1 > output/cargo-metadata.json; cp Cargo.lock output/; python scripts/export.py output/cargo-metadata.json > output/sbom-source.spdx.json; python scripts/validate.py output/sbom-source.spdx.json .cache/context.jsonld .cache/model.ttl']))
checks.append(run('license',['cargo','deny','check','licenses']))
checks.append(collect_development_audit(pathlib.Path('.'), P))
checks.append(run('binary',['bash','-ec', 'cargo auditable build --release --locked --target x86_64-unknown-linux-gnu && test "$(target/x86_64-unknown-linux-gnu/release/selfcert-example)" = \'{"message":"Hello, world!"}\' && cargo metadata --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu > output/cargo-metadata-target.json && python scripts/binary.py && python scripts/validate.py output/sbom-binary.spdx.json .cache/context.jsonld .cache/model.ttl && python scripts/distribution.py collect']))
dump('technical-results.json',checks)
cat=json.loads(pathlib.Path('compliance/gemara-controls.json').read_text())
results=[]
for c,r in zip(cat['controls'],checks,strict=True):
    result='Passed' if r['exit']==0 else ('Unknown' if r['exit']==127 else 'Failed')
    msg=f"{r['id']} exit={r['exit']}; see {r['id']}.log"
    ref=lambda x:{'reference-id':'SELFCERT','entry-id':x}
    results.append({'name':c['title'],'result':result,'message':msg,'control':ref(c['id']),'assessment-logs':[{'requirement':ref(c['id']+'-01'),'description':c['title'],'result':result,'message':msg,'applicability':['project'],'steps':[msg],'steps-executed':1,'start':r['start'],'end':r['end']}]})
status='Passed' if all(r['exit']==0 for r in checks) else 'Failed'
log={'metadata':{'id':'SELFCERT-EVAL','type':'EvaluationLog','gemara-version':'1.6.0','description':'Technical checks only','author':{'id':'ci','name':'selfcert CI','type':'Software'}},'target':{'id':'selfcert-example','name':'selfcert-example','type':'Software','version':os.getenv('GITHUB_SHA','local')},'result':status,'evaluations':results}
dump('gemara-evaluation.json',log)
print('Technical checks:',status)
