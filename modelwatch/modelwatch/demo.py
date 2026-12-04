from .database import init_db, rows
from .registry import create_model
from .services.assessment import controls_for_model, save_assessment

SAMPLES=[
 {'name':'ClearPath Candidate Ranking','version':'1.0.0','developer':'Northstar Analytics (fictional)','model_type':'Predictive ML','purpose':'Rank and shortlist job candidates for recruiter review using application information.','intended_users':'Recruiters and talent acquisition teams','deployment_context':'EU hiring workflow; human recruiter makes final decision; personal data and candidate scoring','capabilities':'Candidate ranking, skill matching, summarisation','limitations':'May reflect historical hiring bias; performance varies by role and language','training_data':'Provider states historical CV and job outcome data; provenance not independently verified','evaluation_results':'Offline ranking test disclosed; subgroup performance evidence pending','known_risks':'Discrimination, privacy, automation bias','risk_classification':'Potential high-risk — legal classification pending','jurisdiction':'EU','organisation_role':'Deployer'},
 {'name':'Helio Support Assistant','version':'2.1.0','developer':'Helio Systems (fictional)','model_type':'Narrow conversational AI','purpose':'Answer public product FAQs and route unresolved queries to support agents.','intended_users':'Customers and support agents','deployment_context':'Public website; no sensitive personal data intended; human escalation available','capabilities':'FAQ retrieval, response drafting, ticket routing','limitations':'Can provide inaccurate answers; knowledge base coverage is incomplete','training_data':'Vendor documentation describes licensed and public text; details partially disclosed','evaluation_results':'FAQ accuracy and escalation tests completed; red-team summary available','known_risks':'Hallucination, misleading output, prompt injection','risk_classification':'Limited / low impact','jurisdiction':'EU, UK','organisation_role':'Deployer'},
 {'name':'Aster Imaging Triage','version':'0.9.0','developer':'Aster MedTech (fictional)','model_type':'Computer vision','purpose':'Prioritise medical images for clinician review; does not diagnose or replace clinicians.','intended_users':'Radiology clinicians','deployment_context':'Hospital workflow; clinician review required; health data processed','capabilities':'Image prioritisation and anomaly flagging','limitations':'Not validated for all scanners or populations; not for autonomous diagnosis','training_data':'Provider summary of de-identified imaging cohorts; independent provenance audit outstanding','evaluation_results':'Retrospective validation reported; prospective site validation incomplete','known_risks':'Missed findings, dataset shift, privacy, overreliance','risk_classification':'Potential high-risk — legal classification pending','jurisdiction':'EU','organisation_role':'Deployer'}]

def seed_demo():
    init_db()
    if rows('SELECT id FROM models LIMIT 1'): return
    for sample in SAMPLES:
        mid=create_model(sample,actor='system.demo_seed')
        model=next(x for x in __import__('modelwatch.registry',fromlist=['list_models']).list_models() if x['id']==mid)
        entries=[]
        for c in controls_for_model(model):
            if c['applicable']:
                entries.append({'framework':c['framework'],'control_id':c['id'],'applicable':True,'status':'Not assessed','evidence':'','reviewer_comment':'','remediation':'Review applicability and attach evidence.'})
        if entries: save_assessment(mid,entries,reviewer='system.demo_seed')
