import tempfile
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pytest
from core import *

@pytest.fixture
def store(tmp_path):return Store(tmp_path)
def test_approval_restart_meeting(store):
    t=start(store,demo_records()[1],financials=demo_records()[1])
    state,pending=get_snapshot(Store(store.path),t)
    assert pending[0]['type']=='approval'
    assert not store.rows('actions')
    state,pending=resume(Store(store.path),t,{'choice':'Approve'})
    assert pending[0]['type']=='reply'
    assert len(store.rows('actions'))==1
    state,pending=resume(Store(store.path),t,{'text':'Interested in a meeting'})
    assert pending[0]['draft']['kind']=='meeting' and not store.rows('meetings')
    state,pending=resume(Store(store.path),t,{'choice':'Approve'})
    assert not pending and len(store.rows('meetings'))==1 and len(store.rows('actions'))==2
    assert set(AGENTS).issubset({x['agent'] for x in state['trace']})
    with pytest.raises(ValueError):resume(store,t,{'choice':'Approve'})
def test_rejection(store):
    t=start(store,demo_records()[1])
    state,p=resume(store,t,{'choice':'Reject'})
    assert not p and not store.rows('actions') and 'Rejected' in state['outcome']
def test_regenerate_edit(store):
    t=start(store,demo_records()[1])
    old=get_snapshot(store,t)[1][0]['draft']['body']
    state,p=resume(store,t,{'choice':'Regenerate'})
    assert p and state['revision']==1 and old!=p[0]['draft']['body']
    assert not store.rows('actions')
    state,p=resume(store,t,{'choice':'Edit & Approve','body':'Approved edited test message'})
    assert 'Approved edited test message' in store.rows('actions')[0]['body']
def test_optout(store):
    t=start(store,demo_records()[1]);resume(store,t,{'choice':'Approve'})
    s,p=resume(store,t,{'text':'Please unsubscribe and stop contacting me.'})
    assert s['classification']=='Opt-out' and not p and len(store.rows('actions'))==1
    assert store.opted_out('Demo',demo_records()[1]['email'])
def test_followup(store):
    t=start(store,demo_records()[1]);resume(store,t,{'choice':'Approve'})
    s,p=resume(store,t,{'text':'No response'})
    assert p[0]['draft']['kind']=='followup';resume(store,t,{'choice':'Approve'})
    assert len(store.rows('actions'))==2
def test_duplicate(store):
    start(store,demo_records()[1])
    with pytest.raises(ValueError):start(store,demo_records()[1])
def test_pricing_escalation(store):
    t=start(store,demo_records()[1]);resume(store,t,{'choice':'Approve'})
    s,p=resume(store,t,{'text':'Please send a price quotation'})
    assert s['classification']=='Pricing / management' and not p
    assert len(store.rows('actions'))==1 and 'Escalated' in s['outcome']
def test_invalid_contact(store):
    t=start(store,demo_records()[-1]);s,p=get_snapshot(store,t)
    assert not p and not store.rows('actions') and s['stage']=='complete'
def test_hazard_live(store):
    r=demo_records()[0].copy();r.update(company='Authorized sample',email='staff@example.com')
    t=start(store,r,'Live');s,p=get_snapshot(store,t)
    assert s['research']['hazard_review'] and not p and not store.rows('actions')
def test_live_manual_only(store):
    r=demo_records()[1].copy();r.update(company='Authorized sample',email='staff@example.com')
    t=start(store,r,'Live');resume(store,t,{'choice':'Approve'})
    assert store.rows('actions')[0]['status']=='Approved draft — not sent'
def test_profitability_and_unknowns():
    p=profitability(dict(quantity_kg=1000,buy_rate=480,sell_rate=620,transport=15000,handling=5000,processing=5000))
    assert p['profit']==115000 and p['revenue']==620000
    assert profitability({})['profit'] is None
def test_scoring(store):
    t=start(store,demo_records()[1]);s,p=get_snapshot(store,t);q=s['qualification']
    assert 0<=q['score']<=100 and sum(q['components'].values())==q['score']
@pytest.mark.parametrize('reply,expected',[('unsubscribe','Opt-out'),('Not interested','Not interested'),('Can you quote?','Pricing / management'),('Interested in meeting','Interested'),('No response','No response'),('Please explain services','More information')])
def test_classifier(reply,expected):assert classify_reply(reply)==expected
def test_idempotent_tool(store):
    args={'db_dir':str(store.path),'thread_id':'t','mode':'Demo','action':{'kind':'introduction','recipient':'a@example.invalid','body':'sample'},'decision':{'choice':'Approve'}}
    record_approved_action.invoke(args);record_approved_action.invoke(args)
    assert len(store.rows('actions'))==1
def test_tool_blocks_without_approval(store):
    with pytest.raises(ValueError):record_approved_action.invoke({'db_dir':str(store.path),'thread_id':'t','mode':'Demo','action':{'kind':'introduction','recipient':'a@example.invalid','body':'sample'},'decision':{'choice':'Reject'}})
def test_duplicate_recipient_action(store):
    r=demo_records()[1]
    a=start(store,r);resume(store,a,{'choice':'Approve'})
    r2={**r,'company':'Distinct fictional company'}
    b=start(store,r2);s,p=resume(store,b,{'choice':'Approve'})
    assert not p and 'duplicate' in s['outcome'] and len(store.rows('actions'))==1
def test_bad_approval_can_recover(store):
    t=start(store,demo_records()[1])
    with pytest.raises(ValueError):resume(store,t,{'choice':'bogus'})
    assert get_snapshot(store,t)[1][0]['type']=='approval'
    resume(store,t,{'choice':'Reject'})
def test_process_restart(store):
    import subprocess
    code="from core import *;import sys; s=Store(sys.argv[1]); print(start(s,demo_records()[1]))"
    p=subprocess.run([sys.executable,'-c',code,str(store.path)],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,check=True)
    tid=p.stdout.strip().splitlines()[-1]
    code="from core import *;import sys; s=Store(sys.argv[1]); v,p=resume(s,sys.argv[2],{'choice':'Approve'}); print(p[0]['type'])"
    q=subprocess.run([sys.executable,'-c',code,str(store.path),tid],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,check=True)
    assert q.stdout.strip().endswith('reply') and len(store.rows('actions'))==1
