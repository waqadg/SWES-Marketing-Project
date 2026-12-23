from __future__ import annotations
import io, json, os
from pathlib import Path
import pandas as pd
import streamlit as st
from core import (Store, ROOT, FIELDS, AGENTS, start, resume, retry, get_snapshot, demo_records,
                  profitability, number, graph)
from company import BUSINESS, SERVICES

st.set_page_config(page_title="SWES Marketing Management",page_icon="🌿",layout="wide")
st.markdown("""<style>
[data-testid="stSidebar"] {background:#e8f4ed;}
[data-testid="stMetric"] {background:white;border:1px solid #d3e9dc;border-radius:12px;padding:16px;}
h1,h2,h3{color:#125b3b;}
</style>""",unsafe_allow_html=True)
store=Store()
if 'page' not in st.session_state:st.session_state.page='Marketing Dashboard'
if 'mode' not in st.session_state:st.session_state.mode='Demo'
with st.sidebar:
    if (ROOT/'assets/logo.jpeg').exists():st.image(str(ROOT/'assets/logo.jpeg'),width=160)
    st.caption('SustainWise Eco Solutions')
    mode=st.radio('Operating mode',['Demo','Live'],key='mode',horizontal=True)
    st.caption('DEMO: fictional companies; no network messages.' if mode=='Demo' else 'LIVE: authorized imports and manual handoff only; no messages sent.')
    pages=['Marketing Dashboard','Agent Control Center','Client Discovery','Qualified Leads','Client Database','Profitability Analysis','Communication Center','Pending Human Approvals','Follow-up Management','Meetings Calendar','Reports and Analytics','Business Profile and Settings']
    page=st.radio('Workspace',pages,key='page',label_visibility='collapsed')
    st.divider()
    st.caption('Academic MVP • LangGraph + SQLite')
workflows=store.rows('workflows',mode)
leads=store.rows('leads',mode)
actions=store.rows('actions',mode)
meetings=store.rows('meetings',mode)
pending=[r for r in workflows if r['status']=='Pending approval']
waiting=[r for r in workflows if r['status']=='Awaiting reply']
def status_banner():
    st.caption(f"{mode.upper()} MODE · " + ('All activity simulated' if mode=='Demo' else 'Real records may be imported; outbound actions are manual handoffs'))
def safe_df(rows):
    df=pd.DataFrame(rows)
    for col in df.select_dtypes(include='object').columns:
        df[col]=df[col].map(lambda v: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
    return df
def exports(rows,name):
    if not rows:return
    df=safe_df(rows)
    a,b=st.columns(2)
    a.download_button('Export CSV',df.to_csv(index=False).encode('utf-8-sig'),name+'.csv','text/csv')
    buf=io.BytesIO();df.to_excel(buf,index=False,engine='openpyxl')
    b.download_button('Export Excel',buf.getvalue(),name+'.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
def table(rows,columns=None):
    if not rows:st.info('No records yet. Start a workflow in Client Discovery.');return
    df=pd.DataFrame(rows)
    if columns:df=df[[c for c in columns if c in df.columns]]
    st.dataframe(df,hide_index=True,width="stretch")
def choose(rows,key):
    if not rows: st.info('No matching workflows.');return None
    options={r['thread_id']:r['company']+' · '+r['status'] for r in rows}
    return st.selectbox('Select workflow',list(options),format_func=options.get,key=key)
def show_snapshot(tid):
    state,interrupts=get_snapshot(store,tid)
    if not state: st.warning('No saved checkpoint yet.');return
    st.caption('Thread ID: '+tid)
    q=state.get('qualification')
    if q:
        a,b,c=st.columns(3);a.metric('Lead score',str(q['score'])+'/100');b.metric('Priority',q['priority']);c.metric('Hazard review','Required' if q['hazard_review'] else 'Not flagged')
    if state.get('research'):
        with st.expander('Research and source evidence'):
            st.json(state['research'])
    if state.get('contact'):
        with st.expander('Contact readiness'):
            st.json(state['contact'])
    if state.get('outcome'):st.success(state['outcome'])
    if interrupts:
        it=interrupts[0]
        if it['type']=='approval':
            draft=it['draft']
            st.subheader('Management approval required')
            if it['hazard_review']: st.warning('Potential hazardous waste: qualified assessment is required. Do not make handling or compliance commitments.')
            st.write('**Action:** '+draft['kind'].title()+'  ·  **Recipient:** '+draft['recipient'])
            st.write('**Subject:** '+draft['subject'])
            if draft.get('slot'):st.write('**Proposed local calendar time:** '+draft['slot']+' PKT')
            if draft.get('profile'):st.info('Company profile sharing is included in the approved draft; the MVP does not attach or transmit it externally.')
            # A changing key replaces the editor on regenerate, but persists typing on a normal rerun.
            text=st.text_area('Review / edit draft',draft['body'],height=220,key=f"draft-{tid}-{state.get('revision',0)}-{draft['kind']}")
            choice=st.radio('Management decision',it['options'],horizontal=True,key=f'choice-{tid}-{draft["kind"]}')
            if st.button('Submit decision',type='primary',key='decision-'+tid):
                if choice=='Edit & Approve' and not text.strip():st.error('Please enter revised text.')
                else:
                    try:resume(store,tid,{'choice':choice,'body':text});st.rerun()
                    except Exception as e:st.error(f'Unable to resume: {type(e).__name__}: {e}')
        else:
            st.subheader('Client response')
            st.info('Workflow paused at the persistent reply checkpoint. '+('Use fictional replies below.' if mode=='Demo' else 'Paste an authorized client response only.'))
            if mode=='Demo':
                samples=['Interested, can we schedule a meeting?','What is your price per kg?','We are not interested at present.','Please unsubscribe and do not contact us.','No response','Please provide more information.']
                example=st.selectbox('Simulated reply',samples,key='example-'+tid)
            else:example=''
            reply=st.text_area('Reply text',example,key='reply-'+tid+str(example),height=110)
            if st.button('Process client reply',type='primary',key='replybutton-'+tid):
                try:resume(store,tid,{'text':reply});st.rerun()
                except Exception as e:st.error(f'Unable to resume: {e}')
    elif state.get('stage')!='complete':
        if st.button('Retry saved checkpoint',key='retry-'+tid):
            try:retry(store,tid);st.rerun()
            except Exception as e:st.error(str(e))
    with st.expander('Agent execution history',expanded=False):
        table(state.get('trace',[]),['agent','detail','at'])
    if state.get('classification'):st.write('**Client response:** '+state['classification'])
    if state.get('qualification'):
        with st.expander('Scoring explanation'):
            st.json(state['qualification'])
st.title(page)
status_banner()
if page=='Marketing Dashboard':
    st.markdown('Track your industrial waste and scrap marketing pipeline.')
    cols=st.columns(4)
    for col,label,val in zip(cols,['Discovered leads','Qualified leads','High priority','Awaiting approval'],[len(leads),sum(r['score'] is not None for r in leads),sum(r['priority']=='High' for r in leads),len(pending)]):col.metric(label,val)
    cols=st.columns(3)
    cols[0].metric('Approved / simulated actions',len(actions));cols[1].metric('Awaiting replies',len(waiting));cols[2].metric('Meeting records',len(meetings))
    st.subheader('Lead priority distribution')
    if leads:
        count=pd.Series([r['priority'] or 'Unqualified' for r in leads]).value_counts()
        st.bar_chart(count)
    else:st.info('No workflows yet. Choose Client Discovery to begin with the synthetic dataset.')
    st.subheader('Recent workflows');table(workflows[-8:],['company','status','updated'])
elif page=='Client Discovery':
    st.subheader('Find and select potential clients')
    if mode=='Demo':
        records=demo_records()
        st.info('These are fictional companies, contacts, quantities and source URLs. No actual business data or outreach.')
    else:
        st.warning('Live MVP imports operator-authorized contact lists only. Search APIs, LinkedIn, email and calendar connectors are not enabled.')
        file=st.file_uploader('Authorized contacts (CSV / XLSX)',type=['csv','xlsx'])
        confirm=st.checkbox('I confirm this data is authorized for business outreach and opt-outs are respected.')
        if not file or not confirm:st.stop()
        try:
            df=pd.read_csv(file,dtype=str,keep_default_na=False) if file.name.lower().endswith('.csv') else pd.read_excel(file,dtype=str,keep_default_na=False)
            df.columns=[str(c).strip().lower() for c in df.columns]
            if not {'company','city','industry'}.issubset(df.columns):raise ValueError('Required columns: company, city, industry; use the sample template.')
            records=df.fillna('').to_dict('records')
            records=[r for r in records if r.get('company','').strip() and r.get('city','').strip()]
        except Exception as e:st.error(str(e));st.stop()
    if not records:st.warning('No records found.');st.stop()
    a,b=st.columns(2)
    cities=a.multiselect('Geographical areas',sorted({r.get('city','') for r in records}))
    industries=b.multiselect('Industries',sorted({r.get('industry','') for r in records}))
    filtered=[r for r in records if (not cities or r.get('city') in cities) and (not industries or r.get('industry') in industries)]
    table(filtered,['company','industry','city','contact_role','waste_evidence'])
    if not filtered:st.stop()
    i=st.selectbox('Lead to process',range(len(filtered)),format_func=lambda n:filtered[n]['company']+' · '+filtered[n]['city'])
    selected=filtered[i]
    st.subheader('Workflow configuration')
    lang=st.radio('Outreach language',['English','Urdu'],horizontal=True)
    llm=st.checkbox('Optional LLM-assisted draft (API costs may apply)',disabled=not bool(os.getenv('OPENAI_API_KEY')))
    profile=st.checkbox('Include company-profile sharing in the proposed action',value=True)
    with st.expander('Editable commercial inputs (blank = unknown)'):
        financials={};cols=st.columns(3)
        for n,k in enumerate(FIELDS):financials[k]=cols[n%3].text_input(k.replace('_',' ').title(),str(selected.get(k,'') or ''),key=f'input-{selected["company"]}-{k}')
        calc=profitability(financials)
        if calc['profit'] is None:st.caption('Missing or invalid inputs: '+', '.join(calc['missing']))
        else:st.metric('Estimated gross contribution',f"PKR {calc['profit']:,.0f}",f"{calc['margin']:.1f}% margin" if calc['margin'] is not None else None)
    if st.button('Start supervisor workflow',type='primary'):
        try:
            tid=start(store,selected,mode,lang,llm,profile,financials);st.session_state['new_thread']=tid;st.success('Workflow started and checkpoint saved. Open Pending Human Approvals or Agent Control Center.')
        except Exception as e:st.error(str(e))
    st.download_button('Download sample contact list',(ROOT/'data/demo_leads.csv').read_bytes(),'demo_leads.csv','text/csv')
elif page=='Agent Control Center':
    st.markdown('The supervisor routes tasks according to saved workflow state.')
    for col,agent in zip(st.columns(3),['Supervisor','Discovery','Waste Research']):col.metric(agent,'Ready')
    with st.expander('Eight specialized agents'):
        st.write(', '.join(AGENTS))
    tid=choose(workflows,'control')
    if tid:show_snapshot(tid)
    with st.expander('Actual LangGraph workflow diagram (Mermaid)'):
        with graph(store) as g:st.code(g.get_graph().draw_mermaid(),language='mermaid')
elif page in ('Qualified Leads','Client Database'):
    result=[r for r in leads if r['score'] is not None] if page=='Qualified Leads' else leads
    if page=='Qualified Leads':
        priority=st.multiselect('Priority',['High','Medium','Low'])
        if priority:result=[r for r in result if r['priority'] in priority]
        result.sort(key=lambda r:r['score'],reverse=True)
    display=[{k:v for k,v in r.items() if k!='data'} for r in result]
    table(display);exports(display,'swes_leads')
    tid=choose([r for r in workflows if any(l['id']==r['lead_id'] for l in result)],'database')
    if tid:show_snapshot(tid)
elif page=='Profitability Analysis':
    st.caption('Editable assumptions in PKR. Unknown values remain unknown; estimates are not quotations.')
    defaults={'quantity_kg':'1000','buy_rate':'480','sell_rate':'620','transport':'15000','handling':'5000','processing':'5000'}
    options=['Illustrative example']+[r['company'] for r in leads]
    c=st.selectbox('Load assumptions',options)
    if c!='Illustrative example':
        s=json.loads(next(r['data'] for r in leads if r['company']==c));defaults=s.get('financials',{})
    cols=st.columns(3)
    f={k:cols[n%3].text_input(k.replace('_',' ').title(),str(defaults.get(k,'') or ''),key='calc-'+c+k) for n,k in enumerate(FIELDS)}
    p=profitability(f)
    if p['profit'] is None:st.warning('Unknown because inputs are missing/invalid: '+', '.join(p['missing']))
    else:
        for col,(label,value) in zip(st.columns(4),[('Revenue',p['revenue']),('Total costs',p['cost']),('Estimated profit',p['profit']),('Margin',p['margin'])]):
            col.metric(label,('N/A' if value is None else f'{value:.2f}%' if label=='Margin' else f'PKR {value:,.0f}'))
    st.caption('Cost = purchase + transport + handling + processing. Tax, financing and regulatory costs must be included where relevant.')
elif page=='Communication Center':
    st.subheader('Awaiting replies')
    tid=choose(waiting,'communication')
    if tid:show_snapshot(tid)
    st.subheader('Approved communication history')
    table(actions,['kind','recipient','status','created']);exports(actions,'swes_communication')
elif page=='Pending Human Approvals':
    st.subheader(f'{len(pending)} pending decisions')
    tid=choose(pending,'approval_queue')
    if tid:show_snapshot(tid)
elif page=='Follow-up Management':
    st.subheader('Awaiting response')
    tid=choose(waiting,'followups')
    if tid:show_snapshot(tid)
    st.subheader('Follow-up actions');table([r for r in actions if r['kind']=='followup'])
elif page=='Meetings Calendar':
    st.caption('Local calendar only. Demo meetings are simulated; Live entries are proposals, not calendar bookings.')
    table(meetings,['slot','status','agenda','created']);exports(meetings,'swes_meetings')
    st.subheader('Meeting approval requests')
    meeting_requests=[]
    for row in pending:
        _,ints=get_snapshot(store,row['thread_id'])
        if ints and ints[0].get('draft',{}).get('kind')=='meeting':meeting_requests.append(row)
    tid=choose(meeting_requests,'meet_approval')
    if tid:show_snapshot(tid)
elif page=='Reports and Analytics':
    st.caption('Actual records and measured processing time in this local database.')
    period=st.radio('Reporting period',['All time','Daily','Weekly','Monthly'],horizontal=True)
    from datetime import datetime,timedelta
    import zoneinfo
    cutoff={'Daily':1,'Weekly':7,'Monthly':30}.get(period)
    data=workflows
    if cutoff:
        start_at=datetime.now(zoneinfo.ZoneInfo('Asia/Karachi'))-timedelta(days=cutoff)
        data=[r for r in workflows if datetime.fromisoformat(r['created'])>=start_at]
    col1,col2,col3=st.columns(3)
    col1.metric('Workflows',len(data));col2.metric('Processing seconds',round(sum(r['elapsed'] for r in data),3));col3.metric('Errored',sum(r['status'].startswith('Error') for r in data))
    table(data,['company','status','created','updated','elapsed']);exports(data,'swes_report')
    st.subheader('Audit trail')
    ids={r['thread_id'] for r in data}
    audit=[r for r in store.rows('audit') if r['thread_id'] in ids]
    table(audit,['timestamp','thread_id','event','detail']);exports(audit,'swes_audit')
elif page=='Business Profile and Settings':
    st.subheader(BUSINESS['name'])
    st.write(BUSINESS['website']);st.write(BUSINESS['email']);st.write(BUSINESS['phones'])
    st.write('**Services listed in the company profile**')
    st.write('\n'.join('- '+x for x in SERVICES))
    st.warning(BUSINESS['caveat'])
    if (ROOT/'assets/company_profile.pdf').exists():
        st.download_button('Download supplied company profile',(ROOT/'assets/company_profile.pdf').read_bytes(),'SWES company profile.pdf','application/pdf')
    else:st.info('Add your own authorized company profile to assets/company_profile.pdf.')
    st.write('**LLM configuration:** '+('API key available' if os.getenv('OPENAI_API_KEY') else 'Not configured — no paid API required'))
    st.write('**Persistence:** Local SQLite database and checkpoint file. Keep the runtime directory for restart recovery.')
    st.info('MVP boundary: no live external messaging, automated scraping, calendar synchronization or commercial commitments; approvals in Live mode create manual handoff records. Set secrets in .env on your machine, never in GitHub.')
