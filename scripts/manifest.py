import hashlib,json,pathlib,sys
p=pathlib.Path('output')
def hashes(): return {str(x.relative_to(p)):hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(p.rglob('*')) if x.is_file() and x.name!='manifest.json'}
if sys.argv[1]=='create': (p/'manifest.json').write_text(json.dumps(hashes(),indent=2)+'\n')
else:
    if hashes()!=json.loads((p/'manifest.json').read_text()): raise SystemExit('Evidence mismatch')
    print('Evidence digests match (not authentication)')
