# SPDX-License-Identifier: Apache-2.0
import json, sys, hashlib
from datetime import datetime, timezone
from urllib.parse import quote

def export(m):
    resolve = m['resolve']; root = resolve['root']; assert root, 'single root required'
    pkgs = {p['id']:p for p in m['packages']}
    nodes = {n['id']:n for n in resolve['nodes']}
    # Walk resolved graph, including build/dev/target-conditional dependencies.
    seen=set(); todo=[root]
    while todo:
        k=todo.pop()
        if k in seen: continue
        seen.add(k); todo.extend(nodes[k]['dependencies'])
    base='https://github.com/TakashiNinjouji/selfcert-example/spdx/selfcert-example/'+hashlib.sha256(json.dumps(sorted(seen)).encode()).hexdigest()+'/'
    ci = '_:creationinfo'
    creator_id = base + 'creator'
    g = [{
        'type': 'CreationInfo',
        '@id': ci,
        'specVersion': '3.0.1',
        'created': datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'),
        'createdBy': [creator_id],
    }]
    def add(t,i,**kw):
        g.append({'type':t,'spdxId':i,'creationInfo':ci,**kw}); return i
    add('Tool',base+'tool',name='cargo-metadata-poc-exporter')
    add('Organization', creator_id, name='selfcert-example contributors')
    ids={k:base+'package/'+hashlib.sha256(k.encode()).hexdigest() for k in seen}
    def rel(a,b,t):
        add('Relationship',base+'relationship/'+hashlib.sha256((a+' '+t+' '+b).encode()).hexdigest(),**{'from':a,'to':[b],'relationshipType':t})
    for k in sorted(seen):
        p=pkgs[k]; kw={'name':p['name'],'software_packageVersion':p['version']}
        add('software_Package',ids[k],**kw)
        if p.get('license'):
            lid = add(
                'simplelicensing_LicenseExpression',
                ids[k] + '/declared-license',
                simplelicensing_licenseExpression=p['license'],
            )
            rel(ids[k],lid,'hasDeclaredLicense')
        for dep in sorted(set(nodes[k]['dependencies'])): rel(ids[k],ids[dep],'dependsOn')
    members=[e['spdxId'] for e in g if 'spdxId' in e]
    bom=add('software_Sbom',base+'sbom',rootElement=[ids[root]],element=members,software_sbomType=['source'])
    add('SpdxDocument',base+'document',rootElement=[bom],element=members+[bom],profileConformance=['core','software','simpleLicensing'])
    return {'@context':'https://spdx.org/rdf/3.0.1/spdx-context.jsonld','@graph':g}
if __name__=='__main__':
    with open(sys.argv[1]) as f: m=json.load(f)
    print(json.dumps(export(m),indent=2))
