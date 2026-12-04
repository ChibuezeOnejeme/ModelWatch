REQUIRED=['name','version','developer','model_type','purpose','intended_users','deployment_context','capabilities','limitations','training_data','evaluation_results','known_risks']

def inspect_card(model):
    card=model.get('model_card') or {}
    missing=[k for k in REQUIRED if not str(card.get(k, model.get(k,'')) or '').strip()]
    warnings=[]
    if not str(model.get('evaluation_results','')).strip(): warnings.append('No evaluation or testing results disclosed.')
    if not str(model.get('limitations','')).strip(): warnings.append('Known limitations are not documented.')
    if not str(model.get('intended_users','')).strip(): warnings.append('Intended users are unspecified.')
    if model.get('needs_reassessment'): warnings.append('Model version/material change requires reassessment.')
    return {'complete':len(missing)==0,'completion_pct':round(100*(len(REQUIRED)-len(missing))/len(REQUIRED)),
            'missing_fields':missing,'warnings':warnings,'source_note':'Documentation is developer-/owner-supplied unless separately marked as independently verified.'}
