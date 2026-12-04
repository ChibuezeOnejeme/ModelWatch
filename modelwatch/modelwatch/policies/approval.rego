package modelwatch

import rego.v1

default decision := {"decision": "DENY", "reasons": ["Policy evaluation did not satisfy approval requirements."], "policy": "modelwatch.approval.v1"}

reasons contains "Mandatory Model Card documentation is missing." if input.missing_documentation
reasons contains "One or more critical governance gaps remain unresolved." if input.critical_gaps > 0
reasons contains "Reassessment is required after a material model change." if input.reassessment_required
reasons contains "Technical sign-off is missing." if not input.technical_signoff
reasons contains "Compliance sign-off is missing." if not input.compliance_signoff
reasons contains "A prohibited-use concern remains unresolved." if input.prohibited_use_concern
reasons contains "A required risk assessment has not been evidenced." if input.required_assessment_missing

decision := {"decision": "PERMIT", "reasons": ["All configured internal approval conditions were satisfied."], "policy": "modelwatch.approval.v1"} if {
    count(reasons) == 0
}

decision := {"decision": "DENY", "reasons": sort([r | reasons[r]]), "policy": "modelwatch.approval.v1"} if {
    count(reasons) > 0
}
