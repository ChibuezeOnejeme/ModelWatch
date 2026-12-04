import json
from .database import connect, now, audit, rows

FIELDS=['name','version','developer','model_type','purpose','intended_users','deployment_context','capabilities','limitations','training_data','evaluation_results','known_risks','risk_classification','jurisdiction','organisation_role']

def create_model(data, actor='demo.reviewer'):
    missing=[x for x in ['name','version','developer','model_type','purpose'] if not data.get(x)]
    if missing: raise ValueError('Required fields missing: '+', '.join(missing))
    vals={k:data.get(k,'') for k in FIELDS}
    card=data.get('model_card') or {k:vals[k] for k in FIELDS}
    with connect() as c:
        cur=c.execute('''INSERT INTO models(name,version,developer,model_type,purpose,intended_users,deployment_context,capabilities,limitations,training_data,evaluation_results,known_risks,risk_classification,jurisdiction,organisation_role,model_card,created_at,updated_at)
        VALUES(:name,:version,:developer,:model_type,:purpose,:intended_users,:deployment_context,:capabilities,:limitations,:training_data,:evaluation_results,:known_risks,:risk_classification,:jurisdiction,:organisation_role,:model_card,:created_at,:updated_at)''',
        {**vals,'model_card':json.dumps(card),'created_at':now(),'updated_at':now()})
        mid=cur.lastrowid
    audit('model',mid,'created',actor,{'name':vals['name'],'version':vals['version']}); return mid

def update_model(model_id, data, actor='demo.reviewer'):
    old=get_model(model_id)
    if not old: raise ValueError('Model not found')
    changes={k:data.get(k,old.get(k,'')) for k in FIELDS}
    card={k:changes[k] for k in FIELDS}
    version_changed=changes['version'] != old['version']
    with connect() as c:
        c.execute('''UPDATE models SET name=:name,version=:version,developer=:developer,model_type=:model_type,purpose=:purpose,intended_users=:intended_users,deployment_context=:deployment_context,capabilities=:capabilities,limitations=:limitations,training_data=:training_data,evaluation_results=:evaluation_results,known_risks=:known_risks,risk_classification=:risk_classification,jurisdiction=:jurisdiction,organisation_role=:organisation_role,model_card=:model_card,updated_at=:updated_at,needs_reassessment=:reassess WHERE id=:id''',
          {**changes,'model_card':json.dumps(card),'updated_at':now(),'reassess':int(version_changed or data.get('material_change',False)),'id':model_id})
    audit('model',model_id,'updated',actor,{'version_changed':version_changed})

def get_model(model_id):
    found=rows('SELECT * FROM models WHERE id=?',(model_id,))
    if found:
        found[0]['model_card']=json.loads(found[0]['model_card'] or '{}')
        return found[0]
    return None

def list_models(include_archived=False):
    sql='SELECT * FROM models'+('' if include_archived else ' WHERE archived=0')+' ORDER BY id'
    result=rows(sql)
    for r in result: r['model_card']=json.loads(r['model_card'] or '{}')
    return result

def archive_model(model_id, actor='demo.reviewer'):
    with connect() as c: c.execute('UPDATE models SET archived=1,updated_at=? WHERE id=?',(now(),model_id))
    audit('model',model_id,'archived',actor)
