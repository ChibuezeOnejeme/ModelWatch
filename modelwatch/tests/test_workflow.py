from modelwatch.registry import create_model,get_model,update_model
from modelwatch.services.assessment import controls_for_model,gap_analysis,save_assessment
from modelwatch.services.approval import request_approval
from modelwatch.services.policy import local_decision, evaluate, PolicyUnavailable

BASE={'name':'Test Model','version':'1.0','developer':'Example','model_type':'Predictive ML','purpose':'Provide product FAQ responses','intended_users':'Support agents','deployment_context':'Internal support','capabilities':'FAQ','limitations':'May be wrong','training_data':'Documented corpus','evaluation_results':'Accuracy test','known_risks':'Hallucination','risk_classification':'Low','jurisdiction':'EU','organisation_role':'Deployer'}

def setup_model():
    mid=create_model(BASE); return get_model(mid)

def complete_analysis(model):
    controls=[c for c in controls_for_model(model) if c['applicable']]
    entries=[{'framework':c['framework'],'control_id':c['id'],'applicable':True,'status':'Verified','evidence':'evidence://test/record','reviewer_comment':'Reviewed','remediation':''} for c in controls]
    save_assessment(model['id'],entries)
    return gap_analysis(get_model(model['id']))

def test_complete_evidence_permits_internal_approval():
    m=setup_model(); a=complete_analysis(m)
    result=request_approval(get_model(m['id']),a,True,True,policy_mode='local')
    assert result['decision']=='PERMIT'

def test_missing_documentation_denied():
    m=setup_model(); m['model_card']={'name':'Test Model'}
    for field in ['version','developer','model_type','purpose','intended_users','deployment_context','capabilities','limitations','training_data','evaluation_results','known_risks']: m[field]=''
    a=gap_analysis(m)
    result=request_approval(m,a,True,True,policy_mode='local')
    assert result['decision']=='DENY'
    assert any('documentation' in x.lower() for x in result['reasons'])

def test_critical_gap_denied():
    m=setup_model(); a=complete_analysis(m); a['critical_gaps']=[{'control_id':'critical'}]
    result=request_approval(m,a,True,True,policy_mode='local')
    assert result['decision']=='DENY'

def test_missing_human_signoff_denied():
    m=setup_model(); a=complete_analysis(m)
    result=request_approval(get_model(m['id']),a,True,False,policy_mode='local')
    assert result['decision']=='DENY'
    assert any('Compliance sign-off' in x for x in result['reasons'])

def test_version_change_requires_reassessment_and_denies():
    m=setup_model(); a=complete_analysis(m)
    update_model(m['id'],{'version':'2.0'})
    changed=get_model(m['id']); a=gap_analysis(changed)
    result=request_approval(changed,a,True,True,policy_mode='local')
    assert result['decision']=='DENY'
    assert any('Reassessment' in x for x in result['reasons'])

def test_opa_unavailable_fails_closed(monkeypatch):
    import modelwatch.services.policy as policy
    def fail(*args,**kwargs): raise RuntimeError('offline')
    monkeypatch.setattr(policy.requests,'post',fail)
    try: evaluate({'missing_documentation':False},mode='opa',opa_url='http://127.0.0.1:1')
    except PolicyUnavailable as e: assert 'fails closed' in str(e)
    else: assert False,'Expected fail-closed exception'

def test_opa_http_api_contract(monkeypatch):
    import modelwatch.services.policy as policy
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'result': {'decision':'PERMIT','reasons':['All configured internal approval conditions were satisfied.'],'policy':'modelwatch.approval.v1'}}
    captured={}
    def fake_post(url, json, timeout):
        captured.update({'url':url,'body':json,'timeout':timeout}); return Response()
    monkeypatch.setattr(policy.requests,'post',fake_post)
    result=evaluate({'missing_documentation':False},mode='opa',opa_url='http://opa:8181/v1/data/modelwatch/decision')
    assert result['decision']=='PERMIT' and result['engine']=='OPA'
    assert captured['body']['input']['missing_documentation'] is False
