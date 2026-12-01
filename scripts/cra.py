# SPDX-License-Identifier: Apache-2.0
"""CRA Article 14 deadline simulation, never transmits reports."""
import calendar, datetime as dt, json, sys
from pathlib import Path

def timestamp(s):
    d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Timezone required')
    return d.astimezone(dt.timezone.utc)

def next_month(d):
    y,m=d.year+(d.month==12),d.month%12+1
    return d.replace(year=y,month=m,day=min(d.day,calendar.monthrange(y,m)[1]))

def deadlines(event):
    start=timestamp(event['awareAt']); kind=event['kind']
    if kind not in ('actively-exploited','severe-incident'): raise ValueError('Unsupported event type')
    result={'earlyWarning':start+dt.timedelta(hours=24),'notification':start+dt.timedelta(hours=72)}
    anchor=event.get('fixAvailableAt' if kind=='actively-exploited' else 'notifiedAt')
    if anchor:
        a=timestamp(anchor)
        if a<start: raise ValueError('Invalid anchor chronology')
        result['finalReport']=a+dt.timedelta(days=14) if kind=='actively-exploited' else next_month(a)
    else: result['finalReport']=None
    return {k:v.isoformat() if v else None for k,v in result.items()}

def evaluate(events,now):
    now=timestamp(now); result=[]
    for e in events:
        due=deadlines(e); states={}
        for k,v in due.items():
            submitted=e.get('simulatedSubmissions',{}).get(k)
            states[k]='AWAITING_ANCHOR' if v is None else ('LATE' if timestamp(submitted)>timestamp(v) else 'ON_TIME') if submitted else 'OVERDUE' if now>timestamp(v) else 'PENDING'
        result.append({'id':e['id'],'deadlines':due,'status':states})
    return {'mode':'SIMULATION_ONLY','events':result,'regulatorySubmission':False}
if __name__=='__main__':
    print(json.dumps(evaluate(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2]),indent=2))
