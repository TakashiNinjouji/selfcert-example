# SPDX-License-Identifier: Apache-2.0
import json, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

CRATES_IO = 'registry+https://github.com/rust-lang/crates.io-index'


def cargo_graph(metadata, *, include_dev=True):
    resolve = metadata['resolve']
    root = resolve['root']
    if not root:
        raise ValueError('Cargo metadata must have a single root')
    packages = {package['id']: package for package in metadata['packages']}
    nodes = {node['id']: node for node in resolve['nodes']}
    dependencies = {}
    todo = [root]
    while todo:
        package_id = todo.pop()
        if package_id in dependencies:
            continue
        node = nodes[package_id]
        if include_dev:
            children = set(node['dependencies'])
        else:
            children = {
                dep['pkg'] for dep in node['deps']
                if any(kind['kind'] != 'dev' for kind in dep['dep_kinds'])
            }
        dependencies[package_id] = children
        todo.extend(children)
    return root, {key: packages[key] for key in dependencies}, dependencies


def package_identity(package):
    return package['name'], package['version'], package.get('source')


def package_url(package):
    if package.get('source') == CRATES_IO:
        name, version, _ = package_identity(package)
        return 'pkg:cargo/' + quote(name, safe='') + '@' + quote(version, safe='')
    return None


def graph_base(packages):
    digest = hashlib.sha256(json.dumps(sorted(packages)).encode()).hexdigest()
    return f'https://github.com/TakashiNinjouji/selfcert-example/spdx/selfcert-example/{digest}/'


def package_ids(base, packages):
    return {
        key: base + 'package/' + hashlib.sha256(key.encode()).hexdigest()
        for key in packages
    }


def generator_tools(kind):
    scripts = [('export.py', 'cargo-metadata-poc-exporter')]
    if kind == 'build':
        scripts.append(('binary.py', 'elf-build-sbom-exporter'))
    result = {}
    for filename, name in scripts:
        source = Path(__file__).with_name(filename)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        result[filename] = {
            'name': name,
            'comment': f'Exporter revision: SHA-256 of scripts/{filename}.',
            'verifiedUsing': [{'type': 'Hash', 'algorithm': 'sha256', 'hashValue': digest}],
        }
    return result


def export(m, *, kind='source'):
    root, packages, dependencies = cargo_graph(m)
    base = graph_base(packages)
    ci = '_:creationinfo'
    creator_id = base + 'creator'
    tools = {base + 'tool/' + filename: tool for filename, tool in generator_tools(kind).items()}
    g = [{
        'type': 'CreationInfo',
        '@id': ci,
        'specVersion': '3.0.1',
        'created': datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'),
        'createdBy': [creator_id],
        'createdUsing': list(tools),
    }]
    def add(t,i,**kw):
        g.append({'type':t,'spdxId':i,'creationInfo':ci,**kw}); return i
    for tool_id, tool in tools.items():
        add('Tool', tool_id, **tool)
    add('Organization', creator_id, name='selfcert-example contributors')
    ids = package_ids(base, packages)
    def rel(a,b,t):
        add('Relationship',base+'relationship/'+hashlib.sha256((a+' '+t+' '+b).encode()).hexdigest(),**{'from':a,'to':[b],'relationshipType':t})
    for k in sorted(packages):
        p=packages[k]; kw={'name':p['name'],'software_packageVersion':p['version']}
        url = package_url(p)
        if url:
            kw['software_packageUrl'] = url
        add('software_Package',ids[k],**kw)
        if p.get('license'):
            lid = add(
                'simplelicensing_LicenseExpression',
                ids[k] + '/declared-license',
                simplelicensing_licenseExpression=p['license'],
            )
            rel(ids[k],lid,'hasDeclaredLicense')
        for dep in sorted(dependencies[k]): rel(ids[k],ids[dep],'dependsOn')
    members=[e['spdxId'] for e in g if 'spdxId' in e]
    bom=add('software_Sbom',base+'sbom',rootElement=[ids[root]],element=members,software_sbomType=[kind])
    add('SpdxDocument',base+'document',rootElement=[bom],element=members+[bom],profileConformance=['core','software','simpleLicensing'])
    return {'@context':'https://spdx.org/rdf/3.0.1/spdx-context.jsonld','@graph':g}
if __name__=='__main__':
    with open(sys.argv[1]) as f: m=json.load(f)
    print(json.dumps(export(m),indent=2))
