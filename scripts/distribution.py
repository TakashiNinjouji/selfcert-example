# SPDX-License-Identifier: Apache-2.0
"""Gather original license evidence and gate binary distribution on a bound human review."""
import hashlib,json,shutil,sys,tarfile,datetime
from pathlib import Path
from binary import TARGET,sha,dump,executable_hashes
OUT=Path('output'); RECORD=Path('compliance/records/binary-review.json')
def collect():
    meta=json.loads((OUT/'cargo-metadata-target.json').read_text()); dest=OUT/'third-party'; dest.mkdir(exist_ok=True)
    inventory=[]
    for p in sorted(meta['packages'],key=lambda x:(x['name'],x['version'],x.get('source') or '')):
        if p['name']=='selfcert-example' and p.get('source') is None: continue
        root=Path(p['manifest_path']).parent; label=p['name']+'-'+p['version']; folder=dest/label; folder.mkdir(exist_ok=True)
        files=[]
        for f in sorted(root.iterdir()):
            if f.is_file() and f.name.lower().startswith(('license','licence','copying','copyright','notice','authors','readme')):
                shutil.copyfile(f,folder/f.name); files.append({'path':str((folder/f.name).relative_to(OUT)),'sha256':sha(f)})
        inventory.append({'name':p['name'],'version':p['version'],'license':p.get('license'),'source':p.get('source'),'files':files})
    # Toolchain notices from the actual installed Rust distribution, if present.
    import subprocess
    sysroot=Path(subprocess.check_output(['rustc','--print','sysroot'],text=True).strip()); folder=dest/'rust-toolchain'; folder.mkdir(exist_ok=True)
    for f in (sysroot/'share/doc/rust').glob('**/LICENSE*'):
        if f.is_file(): shutil.copyfile(f,folder/(hashlib.sha256(str(f.relative_to(sysroot)).encode()).hexdigest()[:12]+'-'+f.name))
    dump(OUT/'distribution-inventory.json',{'target':TARGET,'components':inventory,'toolchainFiles':[{'path':str(f.relative_to(OUT)),'sha256':sha(f)} for f in sorted(folder.iterdir())],'binary':{k:v for k,v in json.loads((OUT/'binary-info.json').read_text()).items() if k not in ('sha256','sha512','commit','size')},'lockSha256':sha(Path('Cargo.lock'))})
def gate():
    r=json.loads(RECORD.read_text()); inv=OUT/'distribution-inventory.json'; data=json.loads(inv.read_text());
    if r.get('decision')!='approved' or r.get('reviewer')!='TakashiNinjouji' or r.get('inventorySha256')!=sha(inv) or not r.get('rationale'): raise ValueError('Pending or stale binary obligations review')
    age=(datetime.date.today()-datetime.date.fromisoformat(r['reviewedAt'])).days
    if not 0<=age<=365: raise ValueError('Stale review')
    expected={p['name']+'@'+p['version'] for p in data['components']}|{'rust-std','native-static-inputs','external-dynamic-libraries'}
    rows=r.get('components',[])
    if len(rows)!=len(expected) or {x['id'] for x in rows}!=expected or any(not x.get('selectedLicense') or not x.get('obligations') or x.get('fulfilled') is not True or not x.get('evidence') for x in rows): raise ValueError('Incomplete component obligations review')
    for row in rows:
        if row.get('additionalDeliverables') != 'none' and not (isinstance(row.get('additionalDeliverables'),list) and row['additionalDeliverables']): raise ValueError('Explicit additional deliverables decision required')
        for rel in row.get('additionalDeliverables',[]) if isinstance(row.get('additionalDeliverables'),list) else []:
            path=(Path('compliance/distribution-materials')/rel['path']).resolve()
            if not path.is_relative_to(Path('compliance/distribution-materials').resolve()) or not path.is_file() or sha(path)!=rel['sha256']: raise ValueError('Required distribution material missing or changed')
        for ref in row['evidence']:
            p=(OUT/ref['path']).resolve()
            if not p.is_relative_to(OUT.resolve()) or not p.is_file() or sha(p)!=ref['sha256']: raise ValueError('Review evidence mismatch')
    for f in data['toolchainFiles']+[f for c in data['components'] for f in c['files']]:
        if sha(OUT/f['path'])!=f['sha256']: raise ValueError('Notice changed')
    return r

def package():
    r=gate(); b=Path('target')/TARGET/'release/selfcert-example'; info=json.loads((OUT/'binary-info.json').read_text())
    if any(info.get(algorithm) != value for algorithm, value in executable_hashes(b.read_bytes()).items()):
        raise ValueError('Executable changed since evidence collection')
    root=Path('.cache/package/selfcert-example'); shutil.rmtree(root,ignore_errors=True); root.mkdir(parents=True)
    shutil.copy2(b,root/'selfcert-example'); shutil.copy2('LICENSE',root/'LICENSE'); shutil.copytree('LICENSES',root/'LICENSES'); shutil.copytree(OUT/'third-party',root/'third-party'); shutil.copy2(OUT/'sbom-binary.spdx.json',root/'sbom.spdx.json'); shutil.copy2(OUT/'binary-info.json',root/'build-info.json')
    (root/'SOURCE.md').write_text('Source: https://github.com/TakashiNinjouji/selfcert-example/tree/'+info['commit']+'\nSee reviewed obligations and accompanying third-party material.\n')
    for row in r['components']:
        for rel in row.get('additionalDeliverables',[]) if isinstance(row.get('additionalDeliverables'),list) else []:
            dest=root/'additional-materials'/rel['path']; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(Path('compliance/distribution-materials')/rel['path'],dest)
    dump(root/'THIRD-PARTY-REVIEW.json',r); (root/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(root))+'\n' for p in sorted(root.rglob('*')) if p.is_file()))
    with tarfile.open(OUT/'selfcert-example-linux-x86_64-gnu.tar.gz','w:gz') as t: t.add(root,arcname=root.name)
if __name__=='__main__': {'collect':collect,'gate':gate,'package':package}[sys.argv[1]]()
