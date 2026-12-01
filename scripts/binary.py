# SPDX-License-Identifier: Apache-2.0
"""Collect observed ELF and embedded Cargo evidence; never claim exact runtime completeness."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
from export import export
TARGET='x86_64-unknown-linux-gnu'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def call(*args): return subprocess.check_output(args,text=True)
def dump(p,obj): p.write_text(json.dumps(obj,indent=2)+'\n')
def make_sbom(metadata,audit,info):
    d=export(metadata); g=d['@graph']; doc=next(x for x in g if x['type']=='SpdxDocument'); bom=next(x for x in g if x['type']=='software_Sbom'); root=bom['rootElement'][0]; ci=doc['creationInfo']; base=doc['spdxId'].rsplit('/',1)[0]+'/binary/'+info['sha256']+'/'
    # Re-key the graph to avoid conflating separate source and build documents.
    mapping={x['spdxId']:base+hashlib.sha256(x['spdxId'].encode()).hexdigest() for x in g if 'spdxId' in x}
    def remap(v):
        if isinstance(v,str): return mapping.get(v,v)
        if isinstance(v,list): return [remap(x) for x in v]
        if isinstance(v,dict): return {k:remap(x) for k,x in v.items()}
        return v
    d=remap(d); g=d['@graph']; doc=next(x for x in g if x['type']=='SpdxDocument'); bom=next(x for x in g if x['type']=='software_Sbom'); root=mapping[root]
    embedded={(p['name'],p['version']) for p in audit['packages'] if p.get('kind','runtime')=='runtime'}
    # Retain the target-resolved graph as build context; mark actual embedded observations separately.
    for p in g:
        if p['type']=='software_Package':
            p['comment']='Reported by embedded Cargo runtime inventory' if (p['name'],p['software_packageVersion']) in embedded else 'Target-resolved build context; not asserted to be present in executable'
    def add(t,i,**kw):
        id=base+i; g.append({'type':t,'spdxId':id,'creationInfo':ci,**kw}); doc['element'].append(id); bom['element'].append(id); return id
    def rel(a,b,t): add('Relationship','rel/'+hashlib.sha256((a+t+b).encode()).hexdigest(),**{'from':a,'to':[b],'relationshipType':t})
    binary=add('software_File','executable',name='selfcert-example',verifiedUsing=[{'type':'Hash','algorithm':'sha256','hashValue':info['sha256']}]+([{'type':'Hash','algorithm':'sha512','hashValue':info['sha512']}] if 'sha512' in info else []),comment='ELF x86-64 GNU; see binary-info.json for inventory limitations')
    rel(root,binary,'hasDistributionArtifact'); bom['rootElement']=[binary]; bom['software_sbomType']=['build']
    std=add('software_Package','rust-std',name='Rust standard library (toolchain input)',comment=info['rustc']); rel(binary,std,'dependsOn')
    for lib in info['needed']:
        i=add('software_Package','external/'+lib,name=lib,comment='External ELF DT_NEEDED dependency; not shipped in archive; version on recipient system not known'); rel(binary,i,'hasDynamicLink')
    bom['comment']='Build SBOM: target-resolved Cargo graph, embedded observations, Rust standard library input and direct ELF dependencies. Not a complete static-link or runtime inventory.'
    return d

def collect():
    out=Path('output'); b=Path('target')/TARGET/'release/selfcert-example'; header=call('readelf','-h',str(b)); dynamic=call('readelf','-d',str(b)); program=call('readelf','-l',str(b)); versions=call('readelf','--version-info',str(b))
    if not re.search(r'Machine:.*X86-64',header,re.I) or not re.search(r'Class:.*ELF64',header): raise ValueError('Not x86-64 ELF')
    needed=sorted(set(re.findall(r'\(NEEDED\).*?\[(.*?)\]',dynamic))); interp=re.findall(r'Requesting program interpreter: (.*?)\]',program)
    if 'libc.so.6' not in needed or not any('ld-linux-x86-64.so.2' in x for x in interp): raise ValueError('Not expected GNU dynamic executable')
    audit=json.loads(call('rust-audit-info',str(b))); metadata=json.loads((out/'cargo-metadata-target.json').read_text()); available={(p['name'],p['version']) for p in metadata['packages']}
    if not audit['packages'] or any((p['name'],p['version']) not in available for p in audit['packages']): raise ValueError('Embedded inventory not reconciled with Cargo metadata')
    info={'target':TARGET,'sha256':sha(b),'sha512':hashlib.sha512(b.read_bytes()).hexdigest(),'size':b.stat().st_size,'commit':call('git','rev-parse','HEAD').strip(),'rustc':call('rustc','-Vv'),'needed':needed,'interpreter':interp,'glibcSymbolVersions':sorted(set(re.findall(r'GLIBC_[0-9.]+',versions))),'limitations':['Cargo embedded inventory can overreport','Rust std and native static inputs not exhaustively identified','DT_NEEDED is direct, not full runtime closure','GLIBC symbol versions are not installed library versions']}
    dump(out/'binary-info.json',info); dump(out/'embedded-dependencies.json',audit); (out/'elf.txt').write_text(header+dynamic+program+versions); dump(out/'sbom-binary.spdx.json',make_sbom(metadata,audit,info))
if __name__=='__main__': collect()
