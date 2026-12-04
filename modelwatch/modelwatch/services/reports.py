import json
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from ..database import rows
from .model_card import inspect_card
from .assessment import gap_analysis

def report_data(model):
    analysis=gap_analysis(model)
    approvals=rows('SELECT * FROM approvals WHERE model_id=? ORDER BY id DESC',(model['id'],))
    assessments=rows('SELECT * FROM assessments WHERE model_id=? ORDER BY id',(model['id'],))
    return {'report_type':'Internal compliance assessment report — not an official regulatory certificate','model':{k:v for k,v in model.items() if k!='model_card'},'model_card':inspect_card(model),'assessment':analysis,'evidence_reviewed':assessments,'approval_history':approvals}

def write_json(model,path):
    Path(path).write_text(json.dumps(report_data(model),indent=2,default=str)); return path

def write_pdf(model,path):
    data=report_data(model); styles=getSampleStyleSheet(); story=[]
    story += [Paragraph('ModelWatch',styles['Title']),Paragraph('Internal AI Compliance Assessment Report',styles['Heading2']),Paragraph('<b>Important:</b> This is an internal governance assessment, not a legal opinion, formal conformity assessment, official certificate or CE marking.',styles['BodyText']),Spacer(1,5*mm)]
    m=data['model']; story += [Paragraph('Model information',styles['Heading2'])]
    t=Table([[k.replace('_',' ').title(),str(m.get(k,''))] for k in ['name','version','developer','model_type','purpose','jurisdiction','organisation_role','risk_classification','deployment_status']],colWidths=[48*mm,120*mm]); t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(0,-1),colors.whitesmoke),('VALIGN',(0,0),(-1,-1),'TOP')])); story.append(t)
    a=data['assessment']; story += [Spacer(1,4*mm),Paragraph('Model Card and assessment summary',styles['Heading2']),Paragraph(f"Model Card completeness: {a['card']['completion_pct']}% — missing: {', '.join(a['card']['missing_fields']) or 'none'}",styles['BodyText']),Paragraph(f"Applicable controls: {a['applicable_count']} | Evidence completion: {a['evidence_completion_pct']}% | Verified: {a['verified_count']}",styles['BodyText']),Paragraph('A percentage is a workflow indicator and is not proof of legal compliance.',styles['Italic'])]
    story += [Spacer(1,4*mm),Paragraph('Gaps and corrective actions',styles['Heading2'])]
    gaprows=[['Control','Framework','Severity','Status','Recommended action']]
    gaprows += [[g['control_id'],g['framework'],g['severity'],g['status'],g['remediation']] for g in a['gaps']]
    if len(gaprows)==1: gaprows.append(['No open gaps','','','',''])
    gt=Table(gaprows,repeatRows=1,colWidths=[27*mm,28*mm,20*mm,22*mm,71*mm]); gt.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.3,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('FONTSIZE',(0,0),(-1,-1),7),('VALIGN',(0,0),(-1,-1),'TOP')])); story.append(gt)
    story += [Spacer(1,4*mm),Paragraph('Approval history',styles['Heading2'])]
    for ap in data['approval_history']:
        story.append(Paragraph(f"{ap['created_at']} — {ap['decision']} ({ap['policy_mode']}); reviewer: {ap['reviewer']}; reasons: {ap['reasons']}",styles['BodyText']))
    story += [Spacer(1,4*mm),Paragraph('Framework controls are versioned and require periodic legal/compliance review. Potential statutory interpretation and external conformity assessment must be handled by qualified professionals where applicable.',styles['BodyText'])]
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm).build(story); return path
