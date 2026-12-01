# SPDX-License-Identifier: Apache-2.0
"""Verify a release candidate without extracting untrusted archive paths."""
import hashlib,json,tarfile,sys
from pathlib import Path

from binary import executable_hashes, matches_executable


def verify(out):
    out=Path(out); manifest=json.loads((out/'manifest.json').read_text()); actual={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file() and p.name!='manifest.json'}
    if manifest!=actual: raise ValueError('Manifest mismatch')
    info=json.loads((out/'binary-info.json').read_text()); sbom=json.loads((out/'sbom-binary.spdx.json').read_text()); files=[x for x in sbom['@graph'] if x['type']=='software_File' and x.get('name')=='selfcert-example']
    with tarfile.open(out/'selfcert-example-linux-x86_64-gnu.tar.gz') as t:
        members=t.getmembers(); names=[m.name for m in members];
        if len(names)!=len(set(names)) or any(not (m.isfile() or m.isdir()) or m.name.startswith('/') or '..' in Path(m.name).parts or not (m.name=='selfcert-example' or m.name.startswith('selfcert-example/')) for m in members): raise ValueError('Unsafe or duplicate archive entry')
        def read(n): return t.extractfile('selfcert-example/'+n).read()
        executable = read('selfcert-example')
        if len(files) != 1 or not matches_executable(files[0], info, executable_hashes(executable)):
            raise ValueError('Executable SHA-256/SHA-512 mismatch')
        if read('sbom.spdx.json')!=(out/'sbom-binary.spdx.json').read_bytes(): raise ValueError('Packaged SBOM mismatch')
        hashes={line.split('  ',1)[1]:line.split('  ',1)[0] for line in read('SHA256SUMS').decode().splitlines()}; expected_names={m.name.split('/',1)[1] for m in members if m.isfile() and m.name!='selfcert-example/SHA256SUMS'}
        if set(hashes)!=expected_names or any(hashlib.sha256(read(n)).hexdigest()!=h for n,h in hashes.items()): raise ValueError('Archive file manifest mismatch')
    return {'manifest':'PASS','binaryBinding':'PASS','archive':'PASS','conformance':'NOT_VERIFIED','signature':'VERIFY_SEPARATELY'}
if __name__=='__main__': print(json.dumps(verify(sys.argv[1]),indent=2))
