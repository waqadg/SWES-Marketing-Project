"""Reproducible local smoke evaluation; synthetic data only."""
import csv, tempfile, time
from pathlib import Path
from core import Store, start, resume, get_snapshot, demo_records
CASES=['Interested in a meeting','No response','What is your price?','Not interested','Please unsubscribe','Please explain services','Interested in a meeting','No response','Not interested','No response']
rows=[]
with tempfile.TemporaryDirectory() as temp:
    store=Store(temp)
    for record,reply in zip(demo_records(),CASES):
        t0=time.perf_counter()
        try:
            tid=start(store,record); state,p=get_snapshot(store,tid)
            while p:
                v=p[0]
                state,p=resume(store,tid,{'choice':'Approve'} if v['type']=='approval' else {'text':reply})
            rows.append({'company':record['company'],'score':state['qualification']['score'],
                         'classification':state.get('classification','N/A — contact unavailable'),
                         'outcome':state['outcome'],'completed':state['stage']=='complete','seconds':round(time.perf_counter()-t0,4)})
        except Exception as e:rows.append({'company':record['company'],'completed':False,'outcome':str(e),'seconds':round(time.perf_counter()-t0,4)})
    with open(Path(__file__).parent/'docs/benchmark.csv','w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['company','score','classification','outcome','completed','seconds']);writer.writeheader();writer.writerows(rows)
    print('Workflows:',len(rows),'completed:',sum(r['completed'] for r in rows),'mean seconds:',round(sum(r['seconds'] for r in rows)/len(rows),3))
    print('Actions:',len(store.rows('actions')),'meetings:',len(store.rows('meetings')),'paid API calls: 0')
