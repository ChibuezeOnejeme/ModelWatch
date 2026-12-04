import requests
from ..config import OPA_URL, POLICY_MODE

class PolicyUnavailable(RuntimeError): pass

def local_decision(payload):
    reasons=[]
    if payload.get('missing_documentation'): reasons.append('Mandatory Model Card documentation is missing.')
    if payload.get('critical_gaps',0)>0: reasons.append('One or more critical governance gaps remain unresolved.')
    if payload.get('reassessment_required'): reasons.append('Reassessment is required after a material model change.')
    if not payload.get('technical_signoff'): reasons.append('Technical sign-off is missing.')
    if not payload.get('compliance_signoff'): reasons.append('Compliance sign-off is missing.')
    if payload.get('prohibited_use_concern'): reasons.append('A prohibited-use concern remains unresolved.')
    if payload.get('required_assessment_missing'): reasons.append('A required risk assessment has not been evidenced.')
    return {'decision':'PERMIT' if not reasons else 'DENY','reasons':reasons or ['All configured internal approval conditions were satisfied.'],'policy':'modelwatch.approval.v1'}

def evaluate(payload, mode=None, opa_url=None):
    mode=(mode or POLICY_MODE).lower()
    if mode=='local': return {**local_decision(payload),'engine':'LOCAL_DEVELOPMENT_FALLBACK'}
    if mode!='opa': raise ValueError('MODELWATCH_POLICY_MODE must be opa or local')
    try:
        response=requests.post(opa_url or OPA_URL,json={'input':payload},timeout=3)
        response.raise_for_status(); result=response.json().get('result')
        if not isinstance(result,dict) or result.get('decision') not in ('PERMIT','DENY'): raise ValueError('OPA returned an invalid decision document')
        return {**result,'engine':'OPA'}
    except Exception as exc:
        raise PolicyUnavailable(f'OPA unavailable or invalid response; approval fails closed. Set MODELWATCH_POLICY_MODE=local only for explicit local development. Detail: {exc}') from exc
