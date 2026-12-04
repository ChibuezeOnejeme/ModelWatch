import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
import pandas as pd
import plotly.express as px
from modelwatch.demo import seed_demo
from modelwatch.registry import list_models,create_model,update_model,archive_model,get_model
from modelwatch.database import rows,audit
from modelwatch.services.model_card import inspect_card
from modelwatch.services.assessment import controls_for_model,save_assessment,gap_analysis,latest_assessments
from modelwatch.services.approval import request_approval
from modelwatch.services.reports import write_pdf,write_json
from modelwatch.services.policy import PolicyUnavailable

st.set_page_config(page_title='ModelWatch',page_icon='🛡️',layout='wide')
seed_demo()
NAV=['Overview','Model Registry','Model Card Observatory','Regulatory Frameworks','Compliance Assessment','Risk and Gap Analysis','Deployment Approval','Reports','Audit Trail','Settings']
st.sidebar.title('🛡️ ModelWatch'); st.sidebar.caption('Enterprise AI Governance'); page=st.sidebar.radio('Navigation',NAV)
models=list_models();
def model_picker():
    opts={f"{m['name']} · v{m['version']} (#{m['id']})":m for m in models}
    label=st.selectbox('Select model',list(opts)) if opts else None
    return opts.get(label) if label else None

def status_counts():
    return {s:sum(m['deployment_status']==s for m in models) for s in ['Not assessed','Assessment in progress','Gaps identified','Pending human review','Internally approved','Rejected','Reassessment required']}

if page=='Overview':
    st.title('AI Governance Overview'); st.caption('A decision-support workspace for evidence-based AI model oversight.')
    counts=status_counts(); assessed=sum(counts[s] for s in ['Assessment in progress','Gaps identified','Pending human review','Internally approved','Rejected'])
    critical=sum(len(gap_analysis(m)['critical_gaps']) for m in models)
    cols=st.columns(5)
    for col,label,value in zip(cols,['Registered models','Assessed','Internally approved','Rejected / blocked','Reassessment needed'],[len(models),assessed,counts['Internally approved'],counts['Rejected'],sum(bool(m['needs_reassessment']) for m in models)]): col.metric(label,value)
    st.metric('Outstanding critical governance gaps',critical)
    left,right=st.columns(2)
    with left:
        st.subheader('Deployment status distribution'); st.plotly_chart(px.pie(names=list(counts),values=list(counts.values()),hole=.45),use_container_width=True)
    with right:
        st.subheader('Model portfolio'); st.dataframe(pd.DataFrame([{'Model':m['name'],'Version':m['version'],'Risk':m['risk_classification'],'Status':m['deployment_status']} for m in models]),use_container_width=True,hide_index=True)
    st.info('Internal approval is an organisational policy decision. It is not a legal compliance determination, conformity assessment or certification.')
elif page=='Model Registry':
    st.title('AI Model Registry')
    with st.expander('＋ Register a model',expanded=False):
        with st.form('new_model'):
            c1,c2=st.columns(2); name=c1.text_input('Model name*'); version=c2.text_input('Version*','1.0.0'); developer=c1.text_input('Developer / provider*'); model_type=c2.selectbox('Model type',['Predictive ML','Generative AI','Computer vision','Narrow conversational AI','General-purpose','Other']); purpose=st.text_area('Intended purpose*'); users=st.text_input('Intended users'); context=st.text_area('Deployment context'); capabilities=st.text_area('Capabilities'); limitations=st.text_area('Known limitations'); training=st.text_area('Training data information'); evaluation=st.text_area('Evaluation and testing results'); risks=st.text_area('Known risks'); risk=st.selectbox('Preliminary risk classification',['Unclassified','Low','Limited','Potential high-risk — legal classification pending','High-risk — legal determination recorded']); jurisdiction=st.text_input('Jurisdiction','EU'); role=st.selectbox('Organisation role',['Deployer','Provider','Provider and deployer','Other']); submitted=st.form_submit_button('Register model')
            if submitted:
                try:
                    mid=create_model({'name':name,'version':version,'developer':developer,'model_type':model_type,'purpose':purpose,'intended_users':users,'deployment_context':context,'capabilities':capabilities,'limitations':limitations,'training_data':training,'evaluation_results':evaluation,'known_risks':risks,'risk_classification':risk,'jurisdiction':jurisdiction,'organisation_role':role})
                    st.success(f'Model #{mid} registered.'); st.rerun()
                except Exception as e: st.error(str(e))
    for m in models:
        with st.expander(f"{m['name']} · v{m['version']} — {m['deployment_status']}"):
            st.write(f"**Provider:** {m['developer']}  |  **Risk:** {m['risk_classification']}  |  **Purpose:** {m['purpose']}")
            with st.form(f"edit_{m['id']}"):
                nv=st.text_input('Version',m['version']); npurpose=st.text_area('Intended purpose',m['purpose']); ncontext=st.text_area('Deployment context',m['deployment_context']); nlim=st.text_area('Known limitations',m['limitations']); neval=st.text_area('Evaluation results',m['evaluation_results']); nrisks=st.text_area('Known risks',m['known_risks']); material=st.checkbox('Other material change'); save=st.form_submit_button('Save changes')
                if save:
                    update_model(m['id'],{'version':nv,'purpose':npurpose,'deployment_context':ncontext,'limitations':nlim,'evaluation_results':neval,'known_risks':nrisks,'material_change':material}); st.success('Updated; reassessment flagged where applicable.'); st.rerun()
            if st.button('Archive model',key=f"archive_{m['id']}"): archive_model(m['id']); st.rerun()
elif page=='Model Card Observatory':
    st.title('Model Card Observatory'); m=model_picker()
    if m:
        result=inspect_card(m); st.progress(result['completion_pct']/100,text=f"Model Card completeness: {result['completion_pct']}%")
        st.caption(result['source_note'])
        c1,c2=st.columns(2)
        with c1: st.subheader('Missing mandatory fields'); st.write(result['missing_fields'] or 'None detected')
        with c2: st.subheader('Observations'); st.write(result['warnings'] or 'No automated flags')
        st.subheader('Documentation snapshot'); st.json(m['model_card'])
        st.warning('Automated checks assess presence and consistency signals only. They do not establish truthfulness or independent verification of developer claims.')
elif page=='Regulatory Frameworks':
    st.title('Regulatory Frameworks and Control Library')
    from modelwatch.services.assessment import load_controls
    library=load_controls()
    for framework,spec in library.items():
        with st.expander(f"{framework} · {spec['version']} · reviewed {spec['review_date']}"):
            st.caption('Control applicability is context-dependent; framework references and review dates must be maintained as law and standards evolve.')
            st.dataframe(pd.DataFrame([{'ID':c['id'],'Reference':c['reference'],'Requirement':c['requirement'],'Applicability':c['applies_if'],'Severity':c['severity'],'Legal review':c.get('legal_review',False)} for c in spec['controls']]),use_container_width=True,hide_index=True)
elif page=='Compliance Assessment':
    st.title('Compliance Assessment'); m=model_picker()
    if m:
        st.write(f"**Purpose:** {m['purpose']}  |  **Jurisdiction:** {m['jurisdiction']}  |  **Role:** {m['organisation_role']}")
        st.info('Controls are filtered using declared jurisdiction, purpose, context and organisational role. Review applicability before recording an assessment; legal interpretation flags are not automated legal conclusions.')
        controls=[c for c in controls_for_model(m) if c['applicable']]; existing={x['control_id']:x for x in latest_assessments(m['id'])}
        with st.form('assessment_form'):
            entries=[]
            for c in controls:
                old=existing.get(c['id'],{}); st.markdown(f"**{c['framework']} · {c['id']}** — {c['severity']}  \n{c['requirement']}  \n*Evidence requested:* {c['evidence']}")
                status=st.selectbox('Assessment status',['Not assessed','Evidence requested','Partially met','Verified','Not applicable'],index=['Not assessed','Evidence requested','Partially met','Verified','Not applicable'].index(old.get('status','Not assessed')) if old.get('status') in ['Not assessed','Evidence requested','Partially met','Verified','Not applicable'] else 0,key='s_'+c['id'])
                evidence=st.text_area('Evidence reference / summary',old.get('evidence',''),key='e_'+c['id'],height=65)
                comment=st.text_input('Reviewer comments',old.get('reviewer_comment',''),key='c_'+c['id'])
                remediation=st.text_input('Remediation',old.get('remediation',''),key='r_'+c['id'])
                entries.append({'framework':c['framework'],'control_id':c['id'],'applicable':True,'status':status,'evidence':evidence,'reviewer_comment':comment,'remediation':remediation})
                st.divider()
            if st.form_submit_button('Save assessment evidence'):
                save_assessment(m['id'],entries); st.success('Assessment entries saved to history.'); st.rerun()
elif page=='Risk and Gap Analysis':
    st.title('Risk and Gap Analysis'); m=model_picker()
    if m:
        a=gap_analysis(m); c1,c2,c3=st.columns(3); c1.metric('Applicable requirements',a['applicable_count']); c2.metric('Evidence completion',f"{a['evidence_completion_pct']}%"); c3.metric('Verified controls',a['verified_count'])
        st.caption('Completion percentages are workflow metrics, not evidence of legal compliance.')
        if a['critical_gaps']: st.error(f"{len(a['critical_gaps'])} critical gap(s) remain open.")
        st.dataframe(pd.DataFrame(a['gaps']),use_container_width=True,hide_index=True)
elif page=='Deployment Approval':
    st.title('Deployment Approval'); m=model_picker()
    if m:
        a=gap_analysis(m); st.write(f"Current status: **{m['deployment_status']}**")
        tech=st.checkbox('Technical sign-off recorded'); compliance=st.checkbox('Compliance sign-off recorded'); prohibited=st.checkbox('Unresolved prohibited-use concern exists'); required=st.checkbox('A required risk assessment is missing'); reviewer=st.text_input('Reviewer','governance.reviewer')
        st.warning('OPA enforces configured internal approval policy. It does not interpret legislation or certify legal compliance.')
        if st.button('Evaluate deployment policy'):
            try:
                result=request_approval(m,a,tech,compliance,reviewer,prohibited,required)
                (st.success if result['decision']=='PERMIT' else st.error)(f"{result['decision']} via {result['engine']}")
                for reason in result['reasons']: st.write('• '+reason)
                st.rerun()
            except PolicyUnavailable as e: st.error(str(e))
        st.subheader('Decision history'); st.dataframe(pd.DataFrame(rows('SELECT decision,reasons,technical_signoff,compliance_signoff,reviewer,policy_mode,created_at FROM approvals WHERE model_id=? ORDER BY id DESC',(m['id'],))),use_container_width=True,hide_index=True)
elif page=='Reports':
    st.title('Compliance Reports'); m=model_picker()
    if m:
        st.caption('Reports are internal assessment artifacts, not official regulatory certificates.')
        if st.button('Generate PDF and JSON report'):
            out=Path('generated_reports'); out.mkdir(exist_ok=True); pdf=out/f"modelwatch_model_{m['id']}.pdf"; js=out/f"modelwatch_model_{m['id']}.json"; write_pdf(m,pdf); write_json(m,js); st.session_state['report_paths']=[str(pdf),str(js)]; st.success('Reports generated.')
        for p in st.session_state.get('report_paths',[]):
            st.download_button('Download '+Path(p).suffix.upper(),Path(p).read_bytes(),file_name=Path(p).name,key=p)
elif page=='Audit Trail':
    st.title('Immutable-style Audit History'); st.caption('Append-only application event log for MVP; production deployments should add tamper-evident storage and access controls.')
    st.dataframe(pd.DataFrame(rows('SELECT * FROM audit_log ORDER BY id DESC LIMIT 500')),use_container_width=True,hide_index=True)
elif page=='Settings':
    st.title('Settings'); st.write('Policy engine mode is configured using environment variables.')
    st.code('OPA_URL=http://opa:8181/v1/data/modelwatch/decision\nMODELWATCH_POLICY_MODE=opa')
    st.write('For explicit offline development only: `MODELWATCH_POLICY_MODE=local`. Local mode is clearly identified in the audit trail. OPA mode fails closed if the OPA service cannot be reached.')
    st.write('Database:',str(__import__('modelwatch.config',fromlist=['DB_PATH']).DB_PATH))
    st.write('Policy: modelwatch/policies/approval.rego')
