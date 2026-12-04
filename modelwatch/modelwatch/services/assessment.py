import json
from pathlib import Path
import yaml
from ..config import CONTROLS_DIR
from ..database import connect, now, audit, rows


def load_controls():
    jf=CONTROLS_DIR/'frameworks.json'
    if jf.exists(): return json.loads(jf.read_text())
    return yaml.safe_load((CONTROLS_DIR/'frameworks.yaml').read_text())

def applicable(control, model):
    cid=control['id']; purpose=(model.get('purpose') or '').lower(); context=(model.get('deployment_context') or '').lower()
    jurisdiction=(model.get('jurisdiction') or '').lower(); role=(model.get('organisation_role') or '').lower()
    if cid.startswith('EU-') and 'eu' not in jurisdiction and 'europe' not in jurisdiction: return False
    if cid=='EU-HR-ANNEXIII-01': return True # Screen is relevant for EU systems; classification is a reviewer/legal determination.
    if cid=='EU-PROVIDER-01': return 'provider' in role
    if cid=='EU-DEPLOYER-01': return 'deployer' in role
    if cid=='EU-GPAI-01': return model.get('model_type','').lower() in ('general-purpose','foundation','llm') or 'general-purpose' in purpose
    if cid=='EU-CONFORMITY-01': return 'high-risk' in (model.get('risk_classification') or '').lower()
    if cid.startswith('GDPR-'):
        personal=any(x in (purpose+' '+context).lower() for x in ['personal data','candidate','employee','customer','patient','individual','personal information'])
        if cid=='GDPR-LAWFUL-01': return personal
        if cid=='GDPR-DPIA-01': return personal and ('high' in (model.get('risk_classification') or '').lower() or 'recruit' in purpose or 'health' in purpose)
        if cid=='GDPR-AUTOMATED-01': return personal and any(x in purpose for x in ['rank','select','decision','recruit','eligibility','score'])
    if cid=='ISO27001-SUPPLIER-01': return bool(model.get('developer'))
    return True

def controls_for_model(model):
    result=[]
    for framework, spec in load_controls().items():
        for control in spec['controls']:
            result.append({'framework':framework,**control,'applicable':applicable(control,model),'version':spec['version'],'review_date':spec['review_date']})
    return result

def save_assessment(model_id, entries, reviewer='demo.reviewer'):
    with connect() as c:
        for e in entries:
            c.execute('''INSERT INTO assessments(model_id,framework,control_id,applicable,status,evidence,reviewer_comment,remediation,assessed_by,assessed_at) VALUES(?,?,?,?,?,?,?,?,?,?)''',
              (model_id,e['framework'],e['control_id'],int(e['applicable']),e['status'],e.get('evidence',''),e.get('reviewer_comment',''),e.get('remediation',''),reviewer,now()))
        c.execute("UPDATE models SET deployment_status='Assessment in progress', updated_at=? WHERE id=?",(now(),model_id))
    audit('model',model_id,'assessment_saved',reviewer,{'controls_saved':len(entries)})

def latest_assessments(model_id):
    # Latest row per control; assessment history remains preserved.
    return rows('''SELECT a.* FROM assessments a JOIN (SELECT control_id,MAX(id) mid FROM assessments WHERE model_id=? GROUP BY control_id) x ON a.id=x.mid WHERE a.model_id=? ORDER BY a.framework,a.control_id''',(model_id,model_id))

def gap_analysis(model):
    card=__import__('modelwatch.services.model_card',fromlist=['inspect_card']).inspect_card(model)
    controls=controls_for_model(model); assessed={x['control_id']:x for x in latest_assessments(model['id'])}
    applicable_controls=[]; gaps=[]; verified=0; evidence_count=0
    for c in controls:
        if not c['applicable']: continue
        a=assessed.get(c['id']); status=a['status'] if a else 'Not assessed'
        entry={**c,'status':status,'evidence':(a or {}).get('evidence',''),'reviewer_comment':(a or {}).get('reviewer_comment','')}
        applicable_controls.append(entry)
        if a and a.get('evidence','').strip(): evidence_count+=1
        if status=='Verified' and a and a.get('evidence','').strip(): verified+=1
        if status not in ('Verified','Not applicable') or not a or not a.get('evidence','').strip():
            gaps.append({'control_id':c['id'],'framework':c['framework'],'severity':c['severity'],'status':status,'requirement':c['requirement'],'remediation':(a or {}).get('remediation','Provide evidence and complete reviewer assessment.')})
    critical=[g for g in gaps if g['severity']=='Critical']
    total=len(applicable_controls)
    return {'card':card,'controls':applicable_controls,'gaps':gaps,'critical_gaps':critical,'applicable_count':total,'verified_count':verified,'evidence_count':evidence_count,'evidence_completion_pct':round(100*evidence_count/total) if total else 0,'verified_pct':round(100*verified/total) if total else 0}
