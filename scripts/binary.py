# SPDX-License-Identifier: Apache-2.0
"""Collect observed ELF and embedded Cargo evidence; never claim exact runtime completeness."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
from export import CRATES_IO, cargo_graph, export, graph_base, package_identity, package_ids
TARGET='x86_64-unknown-linux-gnu'
HASH_ALGORITHMS = ('sha256', 'sha512')

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def call(*args): return subprocess.check_output(args,text=True)
def dump(p,obj): p.write_text(json.dumps(obj,indent=2)+'\n')


def executable_hashes(content):
    return {algorithm: hashlib.new(algorithm, content).hexdigest() for algorithm in HASH_ALGORITHMS}


def matches_executable(node, info, actual):
    hashes = [item for item in node.get('verifiedUsing', []) if item.get('type') == 'Hash']
    for algorithm in HASH_ALGORITHMS:
        values = [item.get('hashValue') for item in hashes if item.get('algorithm') == algorithm]
        if values != [actual[algorithm]] or info.get(algorithm) != actual[algorithm]:
            return False
    return node.get('name') == 'selfcert-example'


def binary_base(packages, info):
    return graph_base(packages) + 'binary/' + info['sha256'] + '/'


def binary_id(base, source_id):
    return base + hashlib.sha256(source_id.encode()).hexdigest()


def audit_identity(package):
    name, version, source = package_identity(package)
    source_kind = 'local' if source is None else 'crates.io' if source == CRATES_IO else source.split('+', 1)[0]
    return name, version, source_kind


def embedded_kinds(metadata, audit):
    root, packages, dependencies = cargo_graph(metadata, include_dev=False)
    ids_by_identity = {audit_identity(package): key for key, package in packages.items()}
    entries = audit['packages']
    keys = [ids_by_identity.get(package_identity(entry)) for entry in entries]
    if (len(ids_by_identity) != len(packages) or len(keys) != len(packages)
            or set(keys) != set(packages)):
        raise ValueError('Embedded Cargo package inventory differs from target non-dev resolution')
    if [key for key, entry in zip(keys, entries) if entry.get('root')] != [root]:
        raise ValueError('Unexpected embedded Cargo root package')
    kinds = {}
    for key, entry in zip(keys, entries):
        indices = entry.get('dependencies', [])
        if any(type(index) is not int or not 0 <= index < len(keys) for index in indices):
            raise ValueError('Invalid embedded Cargo dependency index')
        if {keys[index] for index in indices} != dependencies[key]:
            raise ValueError('Embedded Cargo dependency edges differ from target resolution')
        kind = entry.get('kind', 'runtime')
        if kind not in ('build', 'runtime') or (key == root and kind != 'runtime'):
            raise ValueError('Unexpected embedded Cargo dependency kind')
        kinds[key] = kind
    return kinds


CONTEXT_ONLY = 'Target-resolved Cargo context; no embedded Cargo observation'
EXTERNAL_LIBRARY = 'External ELF DT_NEEDED dependency; not shipped in archive; installed version unknown'
RUST_STD = 'Rust standard library (toolchain input)'


def cargo_observation(kind):
    return f'Embedded Cargo inventory ({kind}); linked bytes not established' if kind else CONTEXT_ONLY


def make_sbom(metadata,audit,info):
    kinds = embedded_kinds(metadata, audit)
    _, packages, _ = cargo_graph(metadata)
    base = binary_base(packages, info)
    d=export(metadata); g=d['@graph']; doc=next(x for x in g if x['type']=='SpdxDocument'); bom=next(x for x in g if x['type']=='software_Sbom'); root=bom['rootElement'][0]; ci=doc['creationInfo']
    # Re-key the graph to avoid conflating separate source and build documents.
    mapping={x['spdxId']:binary_id(base,x['spdxId']) for x in g if 'spdxId' in x}
    def remap(v):
        if isinstance(v,str): return mapping.get(v,v)
        if isinstance(v,list): return [remap(x) for x in v]
        if isinstance(v,dict): return {k:remap(x) for k,x in v.items()}
        return v
    d=remap(d); g=d['@graph']; doc=next(x for x in g if x['type']=='SpdxDocument'); bom=next(x for x in g if x['type']=='software_Sbom'); root=mapping[root]
    observations = {
        mapping[source_id]: cargo_observation(kinds.get(key))
        for key, source_id in package_ids(graph_base(packages), packages).items()
    }
    for p in g:
        if p['type']=='software_Package':
            p['comment'] = observations[p['spdxId']]
    def add(t,i,**kw):
        id=base+i; g.append({'type':t,'spdxId':id,'creationInfo':ci,**kw}); doc['element'].append(id); bom['element'].append(id); return id
    def rel(a,b,t): add('Relationship','rel/'+hashlib.sha256((a+t+b).encode()).hexdigest(),**{'from':a,'to':[b],'relationshipType':t})
    binary=add('software_File','executable',name='selfcert-example',
               verifiedUsing=[{'type':'Hash','algorithm':algorithm,'hashValue':info[algorithm]}
                              for algorithm in HASH_ALGORITHMS],
               comment='GNU x86-64 ELF distribution artifact; see binary-info.json')
    rel(root,binary,'hasDistributionArtifact'); bom['rootElement']=[binary]; bom['software_sbomType']=['build']
    std=add('software_Package','rust-std',name=RUST_STD,comment=info['rustc']); rel(binary,std,'dependsOn')
    for lib in info['needed']:
        i=add('software_Package','external/'+lib,name=lib,comment=EXTERNAL_LIBRARY); rel(binary,i,'hasDynamicLink')
    bom['comment']='Build SBOM: target-resolved Cargo graph, embedded observations, Rust standard library input and direct ELF dependencies. Not a complete static-link or runtime inventory.'
    return d

def inspect_elf(b):
    header=call('readelf','-h',str(b)); dynamic=call('readelf','-d',str(b)); program=call('readelf','-l',str(b)); versions=call('readelf','--version-info',str(b))
    if not re.search(r'Machine:.*X86-64',header,re.I) or not re.search(r'Class:.*ELF64',header): raise ValueError('Not x86-64 ELF')
    needed=sorted(set(re.findall(r'\(NEEDED\).*?\[(.*?)\]',dynamic))); interp=re.findall(r'Requesting program interpreter: (.*?)\]',program)
    if 'libc.so.6' not in needed or not any('ld-linux-x86-64.so.2' in x for x in interp): raise ValueError('Not expected GNU dynamic executable')
    observed = {'needed': needed, 'interpreter': interp,
                'glibcSymbolVersions': sorted(set(re.findall(r'GLIBC_[0-9.]+',versions)))}
    return observed, header+dynamic+program+versions


def collect():
    out = Path('output')
    executable = Path('target') / TARGET / 'release/selfcert-example'
    content = executable.read_bytes()
    observed, elf_report = inspect_elf(executable)
    audit = json.loads(call('rust-audit-info', str(executable)))
    metadata = json.loads((out/'cargo-metadata-target.json').read_text())
    info = {
        'target': TARGET, **executable_hashes(content), 'size': len(content),
        'commit': call('git', 'rev-parse', 'HEAD').strip(),
        'rustc': call('rustc', '-Vv'), 'lockSha256': sha(Path('Cargo.lock')),
        **observed,
        'limitations': [
            'Cargo embedded inventory can overreport',
            'Rust std and native static inputs not exhaustively identified',
            'DT_NEEDED is direct, not full runtime closure',
            'GLIBC symbol versions are not installed library versions',
        ],
    }
    if executable.read_bytes() != content:
        raise ValueError('Executable changed during evidence collection')
    dump(out/'binary-info.json',info)
    dump(out/'embedded-dependencies.json',audit)
    (out/'elf.txt').write_text(elf_report)
    dump(out/'sbom-binary.spdx.json',make_sbom(metadata,audit,info))
if __name__=='__main__': collect()
