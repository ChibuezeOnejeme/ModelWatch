from ..database import connect, now, audit
from .policy import evaluate

def request_approval(model, analysis, technical_signoff=False, compliance_signoff=False, reviewer='demo.reviewer', prohibited_use_concern=False, required_assessment_missing=False, policy_mode=None):
    payload={'missing_documentation':not analysis['card']['complete'],'critical_gaps':len(analysis['critical_gaps']),
      'reassessment_required':bool(model.get('needs_reassessment')),'technical_signoff':bool(technical_signoff),
      'compliance_signoff':bool(compliance_signoff),'prohibited_use_concern':bool(prohibited_use_concern),
      'required_assessment_missing':bool(required_assessment_missing)}
    result=evaluate(payload,mode=policy_mode)
    with connect() as c:
        c.execute('INSERT INTO approvals(model_id,decision,reasons,technical_signoff,compliance_signoff,reviewer,policy_mode,created_at) VALUES(?,?,?,?,?,?,?,?)',
          (model['id'],result['decision'],__import__('json').dumps(result['reasons']),int(technical_signoff),int(compliance_signoff),reviewer,result['engine'],now()))
        status='Internally approved' if result['decision']=='PERMIT' else 'Rejected'
        c.execute('UPDATE models SET deployment_status=?, needs_reassessment=CASE WHEN ?="PERMIT" THEN 0 ELSE needs_reassessment END,updated_at=? WHERE id=?',(status,result['decision'],now(),model['id']))
    audit('model',model['id'],'policy_decision',reviewer,result)
    return result
