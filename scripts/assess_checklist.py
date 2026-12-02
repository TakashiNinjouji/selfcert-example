"""Evaluate coverage and evidence-backed maintainer reviews; not certification."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path

from review_dates import QUESTIONS, check_dates
from scan_evidence import review_development_audit

ROOT = Path('.').resolve()
OUT = ROOT / 'output'

def read(path):
    return json.loads((ROOT / path).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def has_standard(records, standard):
    return isinstance(records, list) and any(
        isinstance(record, dict) and str(record.get('standard')) == standard
        for record in records
    )

def evaluate(rows, reviews, technical, today, *, rustsec_check=None):
    expected = {f'OC-{s}-{i:02}' for s,n in [('5230',34),('18974',35)] for i in range(1,n+1)}
    for data in (rows, reviews):
        if len(data) != len(expected) or {x['id'] for x in data} != expected:
            raise ValueError('Checklist IDs missing, duplicated or unexpected')
    by_id = {x['id']:x for x in reviews}
    checks = {x['id']:x['exit'] for x in technical}
    if len(checks)!=len(technical) or set(checks)!={'reuse','build','sbom','license','audit','binary'}: raise ValueError('Missing, duplicate or unexpected technical checks')
    try:
        conformance = read('compliance/records/conformance.json')
    except (OSError, ValueError):
        conformance = {}
    if not isinstance(conformance, dict):
        conformance = {}
    results = []
    for row in rows:
        review = by_id[row['id']]
        answer = review['answer']
        if answer not in ('yes','no','pending'):
            raise ValueError('Invalid answer: '+row['id'])
        issues = []
        date_check = (
            check_dates(row['id'], conformance.get('reviews'), today)
            if row['id'] in QUESTIONS else None
        )
        for name in row['technicalChecks']:
            if checks.get(name) != 0:
                issues.append('Technical check not successful: '+name)
        is_q17 = row['id'] == 'OC-18974-17'
        if answer == 'yes':
            if is_q17 and (rustsec_check or {}).get('status') != 'PASS':
                issues.append('Missing verified development RustSec evidence')
            if date_check is not None and date_check['status'] != 'PASS':
                issues.append('Completed conformance review date check: ' + date_check['status'])
            if review.get('reviewer') != 'TakashiNinjouji' or not str(review.get('rationale') or '').strip():
                issues.append('Missing authorized reviewer or rationale')
            try:
                date = dt.date.fromisoformat(review['reviewedAt'])
                if not 0 <= (today-date).days <= 365:
                    issues.append('Review future-dated or older than project annual limit')
            except (ValueError, TypeError, KeyError):
                issues.append('Invalid review date')
            refs = review.get('evidence', [])
            if not isinstance(refs,list) or not refs:
                issues.append('Missing reviewed evidence')
                refs = []
            paths = set()
            for ref in refs:
                try:
                    path = (ROOT / ref['path']).resolve()
                    if not path.is_relative_to(ROOT) or path.is_relative_to(OUT) or not path.is_file() or path == ROOT/'compliance/records/assessments.json':
                        raise ValueError('Not a durable repository evidence file')
                    if digest(path) != ref['sha256']:
                        raise ValueError('Digest mismatch')
                    paths.add(path.relative_to(ROOT).as_posix())
                except (ValueError, KeyError, TypeError, OSError) as exc:
                    issues.append('Invalid evidence: '+str(exc))
            if not set(row['candidateEvidence']).issubset(paths):
                issues.append('Required candidate evidence not reviewed')
            # Templates must contain actual operational records for yes answers.
            if 'compliance/records/binary-review.json' in row['candidateEvidence']:
                try:
                    from distribution import gate
                    gate()
                except (ValueError, OSError, KeyError, TypeError) as exc:
                    issues.append('Binary obligations not approved: '+str(exc))
            for filename, fields in {
                'participants.json': ('participants',),
                'operations.json': (),
                'releases.json': (),
                'vulnerabilities.json': (),
                'conformance.json': ('reviews',),
            }.items():
                name = 'compliance/records/'+filename
                if name in row['candidateEvidence']:
                    record = conformance if filename == 'conformance.json' else read(name)
                    if filename == 'participants.json':
                        if not record['participants'] or any(not all(x.get(k) for k in ('competenceAssessment','awarenessAcknowledgement','resourceAssessment')) for x in record['participants']):
                            issues.append('Participant records incomplete')
                    elif filename == 'conformance.json':
                        if not has_standard(record.get('reviews'), row['standard']):
                            issues.append('Standard-specific review missing')
                        if row['id'] in ('OC-5230-33','OC-18974-34') and not has_standard(record.get('affirmations'), row['standard']):
                            issues.append('Explicit affirmation missing')
                    elif not any(record.values()):
                        issues.append('Operational record is an empty template: '+filename)
        status = 'Failed' if answer == 'no' or any(checks.get(n) not in (None,0,127) for n in row['technicalChecks']) else 'Passed' if answer == 'yes' and not issues else 'Unknown'
        result = {**row, 'answer': answer, 'result': status, 'issues': issues, 'review': review}
        if date_check is not None:
            result['completedReviewDates'] = date_check
        if is_q17 and rustsec_check is not None:
            result['developmentRustSecEvidence'] = rustsec_check
        results.append(result)
    for s in ('5230','18974'):
        complete = next(x for x in results if x['id'] == {'5230':'OC-5230-33','18974':'OC-18974-34'}[s])
        if complete['result']=='Passed' and any(x['result']!='Passed' for x in results if x['standard']==s and x is not complete):
            complete['result']='Unknown'; complete['issues'].append('Other checklist items not satisfied')
    return results

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of', type=dt.date.fromisoformat, help='Evaluate evidence on this calendar date (YYYY-MM-DD)')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    rows=read('compliance/checklist.json'); reviews=read('compliance/records/assessments.json'); technical=read('output/technical-results.json')
    now = dt.datetime.now(dt.timezone.utc)
    as_of = args.as_of or now.date()
    rustsec_check = review_development_audit(ROOT, OUT, technical)
    results = evaluate(rows, reviews, technical, as_of, rustsec_check=rustsec_check)
    counts={s:{k:sum(x['standard']==s and x['result']==k for x in results) for k in ('Passed','Failed','Unknown')} for s in ('5230','18974')}
    readiness={'asOf': as_of.isoformat(), 'status':'NOT_DECLARED','readiness':'READY_FOR_FINAL_REVIEW' if all(x['result']=='Passed' for x in results) and all(t['exit']==0 for t in technical) else 'NOT_READY','technicalResult':'Passed' if all(t['exit']==0 for t in technical) else 'Failed','pending':sum(x['result']!='Passed' for x in results),'coverage':counts,'checklist':results}
    (OUT/'readiness.json').write_text(json.dumps(readiness,indent=2)+'\n')
    stamp=now.isoformat(); evaluations=[]
    for x in results:
        msg='; '.join(x['issues']) or ('Maintainer review pending' if x['answer']=='pending' else 'Recorded answer: '+x['answer'])
        ref=lambda id:{'reference-id':'SELFCERT-CHECKLIST','entry-id':id}
        evaluations.append({'name':x['summary'],'result':x['result'],'message':msg,'control':ref(x['id']),'assessment-logs':[{'requirement':ref(x['id']+'-01'),'description':x['instruction'],'result':x['result'],'message':msg,'applicability':['project'],'steps':[msg],'steps-executed':1,'start':stamp,'end':stamp}]})
    log={'metadata':{'id':'SELFCERT-CHECKLIST-EVAL','type':'EvaluationLog','gemara-version':'1.6.0','description':'All 69 checklist assessments; see readiness.json for review evidence','author':{'id':'ci','name':'selfcert CI','type':'Software'}},'target':{'id':'selfcert-example','name':'selfcert-example','type':'Software','version':os.getenv('GITHUB_SHA','local')},'result':'Failed' if any(x['result']=='Failed' for x in results) else 'Unknown' if any(x['result']=='Unknown' for x in results) else 'Passed','evaluations':evaluations}
    (OUT/'gemara-checklist-evaluation.json').write_text(json.dumps(log,indent=2)+'\n')
    print(json.dumps(counts), readiness['readiness'])

if __name__=='__main__':main()
