# SPDX-License-Identifier: Apache-2.0
"""Local consistency checks, not complete external guideline validators."""
import hashlib,json,sys
from pathlib import Path

def digest(p,algorithm): return hashlib.new(algorithm,p.read_bytes()).hexdigest()
def check(doc,metadata,kind,info=None,binary=None):
    graph=doc['@graph']; ids=[e['spdxId'] for e in graph if 'spdxId' in e]; idset=set(ids)
    packages={(e.get('name'),e.get('software_packageVersion')) for e in graph if e['type']=='software_Package'}
    nodes={x['id']:x for x in metadata['resolve']['nodes']}; todo=[metadata['resolve']['root']]; seen=set()
    while todo:
        n=todo.pop()
        if n in seen: continue
        seen.add(n);todo.extend(nodes[n]['dependencies'])
    expected={(p['name'],p['version']) for p in metadata['packages'] if p['id'] in seen}
    checks={'uniqueIds':len(ids)==len(idset),'resolvedPackages':expected<=packages,'relationshipReferences':all(e['from'] in idset and set(e['to'])<=idset for e in graph if e['type']=='Relationship')}
    boms=[e for e in graph if e['type']=='software_Sbom']; checks['context']=len(boms)==1 and boms[0]['software_sbomType']==[kind]
    if kind=='build':
        files=[e for e in graph if e['type']=='software_File' and e.get('name')=='selfcert-example']; hashes={x['algorithm']:x['hashValue'] for x in files[0].get('verifiedUsing',[])} if len(files)==1 else {}
        checks['binaryHashes']=all(hashes.get(a)==info.get(a)==digest(binary,a) for a in ('sha256','sha512'))
        names={e['spdxId']:e.get('name') for e in graph if 'spdxId' in e}
        links={names.get(t) for e in graph if e.get('relationshipType')=='hasDynamicLink' for t in e['to']}
        checks['dynamicLinks']=links==set(info['needed'])
    return {'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks}

def main():
    out=Path('output'); load=lambda n:json.loads((out/n).read_text())
    reports={}
    for label,kind,m in [('source','source','cargo-metadata.json'),('binary','build','cargo-metadata-target.json')]:
        try: reports[label]=check(load('sbom-'+label+'.spdx.json'),load(m),kind,load('binary-info.json') if kind=='build' else None,Path('target/x86_64-unknown-linux-gnu/release/selfcert-example') if kind=='build' else None)
        except (OSError,ValueError,KeyError,TypeError) as e: reports[label]={'status':'ERROR','reason':str(e)}
    # Explicit fail closed: external validators not yet integrated or verified.
    profiles={n:{'source':'UNKNOWN','binary':'UNKNOWN','reason':'Full requirement mapping and validator integration pending'} for n in ['Telco-1.2-draft','CISA-2026','BSI-2.1.0']}
    result={'localConsistency':reports,'profiles':profiles,'qualityGate':'NOT_READY'}
    (out/'sbom-quality.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__': main()
