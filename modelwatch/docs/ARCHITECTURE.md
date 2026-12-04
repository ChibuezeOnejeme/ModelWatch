# ModelWatch Architecture

## Logical flow

```text
Streamlit UI
   │
   ├── Registry service ─────────────── SQLite models
   ├── Model Card service ──────────── completeness / disclosure flags
   ├── Assessment service ──────────── versioned control library + applicability
   │                                      │
   │                                      └── evidence & reviewer assessment rows
   ├── Gap analysis ───────────────── applicable / verified / missing / critical
   ├── Approval service ───────────── OPA HTTP API → Rego policy → PERMIT / DENY
   │                                      └── explicit local dev fallback only
   ├── Reporting service ──────────── ReportLab PDF + JSON
   └── Audit service ───────────────── append-only event history
```

## Policy contract

OPA receives a JSON `input` document with `missing_documentation`, `critical_gaps`, `reassessment_required`, `technical_signoff`, `compliance_signoff`, `prohibited_use_concern` and `required_assessment_missing`. It returns `data.modelwatch.decision`, a JSON object with `decision`, `reasons` and `policy`. The Rego rules are the authoritative approval policy when mode is `opa`. The client rejects malformed responses and fails closed on network/service errors.

## Trust boundaries

Developer/owner Model Card claims are labelled as supplied information. Evidence references and reviewer decisions are separately stored. The application does not infer independent verification from a populated field. OPA evaluates configured internal conditions only; regulatory control applicability and legal status remain subject to human review.

## Persistence

`models` contains the current registry record. `assessments` stores successive assessment rows, preserving prior decisions. `approvals` records every policy result and sign-off state. `audit_log` records key actions. SQLite is suitable for local demonstration; concurrent production deployment requires PostgreSQL and migration/transaction review.
