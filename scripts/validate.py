import json,sys
from pathlib import Path
from rdflib import Graph
from pyshacl import validate
p,context,model=map(Path,sys.argv[1:4]); doc=json.loads(p.read_text())
if doc['@context']!='https://spdx.org/rdf/3.0.1/spdx-context.jsonld': raise SystemExit('unexpected context')
doc['@context']=json.loads(context.read_text())['@context']
g=Graph().parse(data=json.dumps(doc),format='json-ld')
shapes=Graph().parse(model,format='turtle')
ok,_,report=validate(g,shacl_graph=shapes,ont_graph=shapes,advanced=True)
print(report)
raise SystemExit(0 if ok else 1)
