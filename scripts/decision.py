# SPDX-License-Identifier: Apache-2.0
"""Fail-closed readiness view. Never issue a declaration from incomplete evidence."""
import json,sys
from pathlib import Path

def decision(readiness,quality,authorization):
    rows=readiness.get('checklist',[])
    expected={f'OC-{s}-{i:02}' for s,n in [('5230',34),('18974',35)] for i in range(1,n+1)}
    complete=len(rows)==69 and {x['id'] for x in rows}==expected and all(x['result']=='Passed' for x in rows)
    technical=readiness.get('technicalResult')=='Passed'
    # Authorization is not yet authenticated against an approved workflow/commit.
    blockers=[]
    if not complete: blockers.append('CHECKLIST_INCOMPLETE')
    if not technical: blockers.append('TECHNICAL_CHECKS_NOT_PASSED')
    if quality.get('qualityGate')!='PASS': blockers.append('SBOM_QUALITY_NOT_PASSED')
    blockers.extend(['AUTHORIZATION_VERIFICATION_NOT_IMPLEMENTED','ASSURANCE_EXPORTERS_NOT_IMPLEMENTED','INDEPENDENT_VERIFICATION_NOT_COMPLETE'])
    return {'checklistComplete':complete,'technicalPassed':technical,'declarationMode':authorization['declarationMode'],'declarationStatus':'NOT_DECLARED','releaseApproval':authorization['releaseApproval'],'releaseStatus':'BLOCKED','blockers':blockers}
if __name__=='__main__':
    load=lambda p:json.loads(Path(p).read_text())
    print(json.dumps(decision(load('output/readiness.json'),load('output/sbom-quality.json'),load('policies/automation.json')),indent=2))
