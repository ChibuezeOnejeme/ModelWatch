# ModelWatch
## Enterprise AI Compliance & Governance Platform

**Version:** 0.1.0 (functional MVP)  
**Application:** Python + Streamlit  
**Database:** SQLite  
**Policy engine:** Open Policy Agent (OPA) + Rego  
**Reports:** PDF + JSON

ModelWatch is an AI model governance and oversight application. It gives an organisation a structured place to register AI systems, review their documentation, assess relevant governance and regulatory controls, record supporting evidence, identify gaps, obtain internal human sign-offs, evaluate deployment approval policies, and retain an audit history.

It is designed to make the AI governance workflow understandable and reviewable by both technical and non-technical users.

> **Important legal and regulatory limitation**  
> ModelWatch is an internal governance, evidence-management and regulatory-readiness aid. It does not provide legal advice, make a definitive legal determination, certify that a model complies with any law or standard, perform a formal conformity assessment, issue a certificate, or grant CE marking. An internal **PERMIT** means only that the configured organisational approval policy returned a permit based on the information supplied to it. It is not proof of legal compliance. Organisations should obtain qualified legal, privacy, security, safety and conformity-assessment advice where appropriate.

---

## 1. Start here

### Option A — Run with Docker (recommended)

Docker Compose starts the Streamlit application and a real OPA service.

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine with the Compose plugin.
2. Extract the ModelWatch project ZIP.
3. Open a terminal in the extracted `modelwatch/` directory — the directory containing `docker-compose.yml`.
4. Run:

   ```bash
   docker compose up --build
   ```

5. Wait for both containers to start, then open:

   **http://localhost:8501**

6. To stop the application, press `Ctrl+C` in the terminal. To stop detached containers, run:

   ```bash
   docker compose down
   ```

The Compose configuration sets the policy mode to `opa`. Approval decisions are sent to the OPA HTTP API and evaluated using the Rego policy in `modelwatch/policies/approval.rego`. If OPA is unavailable or returns an invalid response, the application fails closed: it does not silently issue an approval.

The SQLite database is stored in a Docker named volume so that normal container restarts do not discard the demo database.

### Option B — Run with Python

Use this option if you want to inspect or modify the code without Docker.

**Requirements**

- Python 3.10 or later is recommended.
- `pip`
- OPA running locally if you want to use the actual Rego policy engine.
- Git is optional.

From the project root:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialise the database and insert the fictional demonstration models:

```bash
python -m modelwatch
```

Start OPA in a separate terminal from the project root:

```bash
docker run --rm -p 8181:8181 \
  -v "$PWD/modelwatch/policies:/policies:ro" \
  openpolicyagent/opa:1.0.0 \
  run --server --addr=0.0.0.0:8181 /policies
```

On Windows PowerShell, use `${PWD}` for the volume path if needed:

```powershell
docker run --rm -p 8181:8181 `
  -v "${PWD}/modelwatch/policies:/policies:ro" `
  openpolicyagent/opa:1.0.0 `
  run --server --addr=0.0.0.0:8181 /policies
```

In another terminal, set the OPA configuration and launch Streamlit:

```bash
# macOS / Linux
export OPA_URL=http://localhost:8181/v1/data/modelwatch/decision
export MODELWATCH_POLICY_MODE=opa
streamlit run modelwatch/app.py
```

```powershell
# Windows PowerShell
$env:OPA_URL="http://localhost:8181/v1/data/modelwatch/decision"
$env:MODELWATCH_POLICY_MODE="opa"
streamlit run modelwatch/app.py
```

Open **http://localhost:8501**.

### Option C — Explicit offline development mode

If OPA is not available, developers can explicitly choose the local Python policy fallback:

```bash
# macOS / Linux
export MODELWATCH_POLICY_MODE=local
streamlit run modelwatch/app.py
```

```powershell
# Windows PowerShell
$env:MODELWATCH_POLICY_MODE="local"
streamlit run modelwatch/app.py
```

This fallback implements the MVP's approval deny conditions in Python. It is **not OPA**, does not execute Rego and is clearly labelled in the approval record as `LOCAL_DEVELOPMENT_FALLBACK`. Use it for offline development and tests only. The default policy mode is `opa`; an unavailable OPA service in OPA mode causes an error and does not automatically switch to local mode.

---

## 2. What problem does ModelWatch solve?

Organisations may use AI systems developed internally or supplied by third-party providers. Before deployment, different teams may need to understand:

- What the AI system is intended to do.
- Who developed it and who will use it.
- Where and how it will be deployed.
- What data and capabilities are involved.
- What limitations and risks have been disclosed.
- Which regulatory or internal governance requirements may apply.
- What evidence exists to support the organisation's assessment.
- Which gaps remain unresolved.
- Who reviewed the system and who authorised its internal use.

These details are often scattered across documents, spreadsheets, emails and review processes. ModelWatch brings the core workflow into one application and records key decisions.

### What ModelWatch is

- An AI model registry and documentation workspace.
- A Model Card completeness and disclosure review tool.
- A context-sensitive regulatory control assessment workflow.
- An evidence and remediation tracker.
- An internal deployment approval workflow using policy-as-code.
- A report-generation and audit-history tool.

### What ModelWatch is not

- It is not an employee AI usage surveillance product.
- It is not a data-loss prevention or employee monitoring tool.
- It does not automatically prove that developer statements are true.
- It does not replace legal counsel, a Data Protection Officer, security testing, clinical validation, independent evaluation or a conformity assessment body.
- It does not automatically determine that every AI system is high-risk.
- It does not issue official regulatory certificates or CE marks.

---

## 3. The end-to-end workflow

The recommended workflow is:

```text
Register an AI model
        |
        v
Review its Model Card
        |
        v
Establish purpose, context, jurisdiction and organisational role
        |
        v
Review which framework controls may apply
        |
        v
Assess controls and record evidence
        |
        v
Review risks, missing evidence and remediation actions
        |
        v
Obtain technical and compliance human sign-offs
        |
        v
Evaluate the internal policy through OPA/Rego
        |
        v
Record PERMIT or DENY and its explanation
        |
        v
Generate PDF / JSON report and review audit history
```

A `PERMIT` is an internal policy outcome, not a regulatory conclusion. A model that changes materially or moves into a different use context should be reassessed.

---

## 4. Application navigation

The Streamlit sidebar provides the following sections.

### 4.1 Overview

The overview is the landing dashboard. It provides a high-level view of the model inventory and governance workflow, including registered models, assessment and deployment status, and outstanding issues represented by the current demo data.

Use this page to understand the overall state of the registry before opening an individual model.

### 4.2 Model Registry

The registry is the source of truth for the model records held by the MVP.

A model record includes fields such as:

- Model name and version.
- Developer or provider.
- Model type.
- Intended purpose.
- Intended users.
- Deployment context.
- Capabilities and limitations.
- Training-data information.
- Evaluation information.
- Known risks.
- Risk classification.
- Jurisdiction.
- The organisation's role, such as provider or deployer.
- Deployment workflow status.
- Model Card information.

The registry supports creating and updating model records and archiving records. Model names and versions are stored with a uniqueness constraint. A version or material change can trigger a reassessment requirement.

**Practical guidance:** write the intended purpose and deployment context as specifically as possible. A general description such as “business automation” is not enough to support a meaningful applicability review. Explain the actual task, affected people, decision influence, operating environment and level of human involvement.

### 4.3 Model Card Observatory

The Observatory checks whether key Model Card information has been supplied and highlights documentation gaps.

It is intended to help reviewers identify:

- Missing mandatory information.
- Incomplete descriptions.
- Missing evaluation or testing information.
- Undisclosed or poorly described limitations.
- Risk disclosures that need reviewer attention.
- Documentation that should be revisited after a model update.

**Important distinction:** information supplied by a developer is a disclosure, not independent proof. A populated field does not mean that the claim has been verified. Reviewers should record the evidence they inspected and distinguish provider statements from independently reviewed evidence.

### 4.4 Regulatory Frameworks

This section displays the control libraries included with the MVP:

1. EU Artificial Intelligence Act (EU AI Act).
2. General Data Protection Regulation (GDPR).
3. NIST AI Risk Management Framework (NIST AI RMF).
4. ISO/IEC 42001.
5. ISO/IEC 27001.

Controls include identifiers, source references, requirement descriptions, applicability guidance, evidence expectations, reviewer questions, severity and framework version/review metadata.

The included library is a **starter selection of controls**, not a complete reproduction of any law, standard or framework. Organisations should maintain and review the library as requirements, interpretations and standards change.

### 4.5 Compliance Assessment

This is where a reviewer records an assessment against controls considered applicable to a selected model.

For each control, the reviewer can record a status, evidence reference or summary, reviewer comment and remediation note.

The available assessment statuses include:

- `Not assessed`
- `Evidence requested`
- `Partially met`
- `Verified`
- `Not applicable`

A `Verified` status should only be selected when the reviewer has inspected appropriate supporting evidence. A `Not applicable` decision should have a reason and should be reviewed where legal interpretation is required.

Saving an assessment creates history rows rather than simply erasing the prior assessment record.

### 4.6 Risk and Gap Analysis

This section summarises the selected model's applicable controls, evidence progress and identified gaps.

It is designed to help reviewers prioritise work such as:

- Obtaining missing evidence.
- Resolving critical control gaps.
- Completing an evaluation.
- Documenting a remediation plan.
- Reviewing a risk classification.
- Determining whether reassessment is necessary.

Any percentage shown is a workflow or evidence-completion indicator. It is **not** a probability of compliance, a legal compliance score or proof that the system meets a regulation.

### 4.7 Deployment Approval

The approval page collects the human sign-off inputs and evaluates the configured organisational policy.

The MVP includes:

- Technical sign-off.
- Compliance sign-off.
- Reviewer identity.
- A prohibited-use concern input.
- A required-risk-assessment-missing input.
- Policy decision and explanation.
- Approval decision history.

The policy can return:

- `PERMIT` — the configured internal policy conditions have been satisfied.
- `DENY` — one or more configured approval conditions have not been satisfied.

The policy checks include missing documentation, critical gaps, reassessment requirements, required risk assessment and missing human sign-offs, as well as unresolved prohibited-use concerns.

OPA enforces the organisation's configured rules. It does not independently interpret legislation, decide legal applicability or certify compliance.

### 4.8 Reports

The reporting page generates downloadable:

- **PDF assessment report** for people who need a readable report.
- **JSON assessment report** for structured data exchange, inspection or future integrations.

Reports are internal assessment artifacts. They are not official certificates, legal opinions or conformity assessment decisions.

### 4.9 Audit Trail

The audit trail displays application events such as model and assessment changes and policy decisions.

The MVP uses an append-only-style event log for application history. This is useful for a prototype and review workflow, but it is not tamper-proof storage. Production deployments should add stronger access controls, protected log storage, integrity verification and retention policies.

### 4.10 Settings

The Settings page displays the configured policy mode, OPA endpoint, database path and policy file information. Environment variables are used to configure the application.

---

## 5. Understanding the regulatory assessment approach

ModelWatch begins with context rather than assuming that every model is subject to every requirement.

Before assessing a control, reviewers should understand at least:

- **Purpose:** What task is the AI system intended to perform?
- **Use context:** How and where will it be used?
- **Affected people:** Who may be affected by its outputs?
- **Jurisdiction:** Which countries or regions are relevant?
- **Organisational role:** Is the organisation acting as a provider, deployer or in another relevant capacity?
- **System characteristics:** Is it a general-purpose AI model, a narrow-purpose system, or part of a larger product or service?
- **Risk and impact:** Could the system affect access to opportunities, essential services, health, safety, rights or other important interests?

The MVP's applicability logic uses declared model information to filter controls. This is a transparent starting heuristic, not a legal classification engine. A human reviewer must confirm applicability and record any relevant interpretation.

### EU AI Act topics represented

The starter control library distinguishes between several different topics, including:

- Screening for prohibited AI practices.
- High-risk AI system classification, including relevant Annex III screening.
- Transparency-related obligations.
- General-purpose AI model considerations.
- Provider responsibilities.
- Deployer responsibilities.
- Conformity assessment topics.

These obligations do not all apply to every model. For example, a control about provider responsibilities should be assessed in light of the organisation's role. A high-risk screening control is not the same as a final legal determination that a system is high-risk.

### GDPR topics represented

The selected GDPR controls include topics such as lawful processing, DPIA considerations and automated decision-making. Whether these topics apply depends on the personal data involved, the purpose and the decision-making context. The presence of personal data alone does not answer every legal question.

### NIST and ISO frameworks

NIST AI RMF, ISO/IEC 42001 and ISO/IEC 27001 are represented as governance and management control references. Their inclusion does not mean that the organisation or model is certified against those standards.

### Control maintenance

The control library is stored in:

```text
modelwatch/controls/frameworks.json
```

Each framework entry contains framework-level version and review-date metadata, with individual controls containing fields such as:

- Control ID.
- Reference.
- Requirement.
- Applicability description.
- Evidence expected.
- Reviewer questions.
- Severity.
- Legal-review indicator, where relevant.

When updating controls, preserve stable IDs where possible, document the source and version, record a review date, and have an appropriately qualified person review legal or standards interpretations.

---

## 6. OPA and policy-as-code

### Why OPA is used

Open Policy Agent is a general-purpose policy engine. ModelWatch uses it to separate internal approval rules from the application interface and workflow code.

The policy is stored at:

```text
modelwatch/policies/approval.rego
```

The Python policy client is:

```text
modelwatch/services/policy.py
```

The approval workflow and decision persistence are handled by:

```text
modelwatch/services/approval.py
```

### How a decision is made

The application builds a structured input containing approval facts such as:

- Whether required documentation is missing.
- Whether critical governance gaps remain.
- Whether reassessment is required.
- Whether technical sign-off is present.
- Whether compliance sign-off is present.
- Whether a prohibited-use concern remains unresolved.
- Whether a required risk assessment is missing.

In OPA mode, the application sends the input to the OPA Data API. The Rego policy evaluates the input and returns a decision object containing a decision and explanatory reasons.

The application stores the decision, reasons, sign-off values, reviewer, policy mode and timestamp in the approvals table.

### Fail-closed behaviour

When configured for OPA, the application does not treat a network error, unavailable service or malformed policy response as approval. It raises a policy-unavailable error and prevents a silent permit.

The local fallback is a separate development implementation and is explicitly identified in records. It should not be mistaken for a live OPA evaluation.

### Changing approval rules

To change internal approval requirements:

1. Review `modelwatch/policies/approval.rego`.
2. Update the Rego rules and any input contract changes in the Python policy client.
3. Add or update automated tests for each new allow/deny condition.
4. Run the tests.
5. Review the policy change with governance stakeholders.
6. Deploy the updated policy and retain a record of the change.

Do not add a rule that automatically permits a model merely because it has a high evidence-completion percentage.

---

## 7. Sample models

The demo dataset contains three fictional models with different purposes and risk considerations.

| Model | Purpose | Example governance considerations |
|---|---|---|
| ClearPath Candidate Ranking | Ranks and shortlists job candidates for recruiter review | Potential high-risk employment use, discrimination, privacy, human oversight |
| Helio Support Assistant | Answers public product FAQs and routes unresolved questions | Transparency, inaccurate outputs, escalation, prompt injection |
| Aster Imaging Triage | Prioritises medical images for clinician review | Health data, safety, validation, dataset shift, clinician oversight |

All providers, products, evidence descriptions and model records are fictional examples for demonstration. They must not be treated as real vendor disclosures or clinical, employment or legal evidence.

The seed operation checks whether model records already exist before inserting the sample models. If you want a fresh demo database, stop the app and remove the configured SQLite database file or Docker volume, then initialise the application again. **This permanently removes the local demo data and any assessment history in that database**, so back it up first if needed.

---

## 8. Project structure

```text
modelwatch/
├── modelwatch/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── demo.py
│   ├── registry.py
│   ├── controls/
│   │   └── frameworks.json
│   ├── data/
│   │   └── model_cards/
│   │       ├── aster_imaging_triage.json
│   │       ├── clearpath_candidate_ranking.json
│   │       └── helio_support_assistant.json
│   ├── policies/
│   │   └── approval.rego
│   └── services/
│       ├── __init__.py
│       ├── approval.py
│       ├── assessment.py
│       ├── model_card.py
│       ├── policy.py
│       └── reports.py
├── docs/
│   ├── ARCHITECTURE.md
│   └── CONTROL_METHODOLOGY.md
├── reports/
│   ├── sample_assessment_report.json
│   └── sample_assessment_report.pdf
├── tests/
│   ├── conftest.py
│   └── test_workflow.py
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
└── requirements.txt
```

### Main code responsibilities

| File or folder | Responsibility |
|---|---|
| `app.py` | Streamlit pages, forms, tables, charts and user interactions |
| `config.py` | Environment-based configuration and project paths |
| `database.py` | SQLite schema, connections, queries and audit-event persistence |
| `registry.py` | Model creation, updates, listing and archiving |
| `demo.py` | Fictional seed models and initial assessment rows |
| `services/model_card.py` | Model Card completeness inspection |
| `services/assessment.py` | Control loading, applicability, assessment persistence and gap analysis |
| `services/policy.py` | OPA API client and explicitly selected local fallback |
| `services/approval.py` | Approval evaluation and decision-history persistence |
| `services/reports.py` | PDF and JSON report generation |
| `controls/frameworks.json` | Versioned starter regulatory and governance control library |
| `policies/approval.rego` | Internal deployment approval policy |
| `tests/` | Automated tests for key workflow and policy conditions |
| `docs/` | Architecture and control-methodology notes |
| `reports/` | Example assessment outputs |

---

## 9. Configuration

ModelWatch reads the following environment variables.

| Variable | Default | Description |
|---|---|---|
| `OPA_URL` | `http://opa:8181/v1/data/modelwatch/decision` | OPA Data API endpoint |
| `MODELWATCH_POLICY_MODE` | `opa` | Policy engine selection: `opa` or explicit `local` fallback |
| `MODELWATCH_DB` | `modelwatch.db` in the project root | SQLite database file path |

For a local Python process, the default OPA hostname `opa` is normally only resolvable inside the Docker Compose network. Set `OPA_URL` to `http://localhost:8181/v1/data/modelwatch/decision` when OPA is running on the host and the Streamlit app is running directly on the host.

For Docker Compose, the internal service address `http://opa:8181/...` is correct because the containers share the Compose network.

---

## 10. Database and stored information

The MVP uses SQLite to keep setup simple and avoid requiring a separate database server.

The database contains four principal tables:

| Table | Purpose |
|---|---|
| `models` | Current model registry records and current workflow status |
| `assessments` | Assessment entries for individual controls, including evidence references and reviewer notes |
| `approvals` | Historical PERMIT/DENY decisions, reasons, sign-offs, reviewer and policy mode |
| `audit_log` | Application events and event details |

The database schema is created by `init_db()` in `modelwatch/database.py`. Running `python -m modelwatch` initialises the database and seeds the fictional models when the registry is empty.

Assessment and approval records are retained as history rows. The model record itself represents the current version and details.

### PostgreSQL migration direction

SQLite is appropriate for a single-user/local MVP. A future PostgreSQL migration should include:

- A database access layer or repository abstraction.
- Explicit schema migrations (for example, Alembic).
- Transaction and concurrency review.
- Indexes for frequently queried fields.
- Backup and restore procedures.
- A migration plan for existing SQLite data.
- Access-control and tenant-isolation design if multiple organisations will share one deployment.

---

## 11. Run the automated tests

Install the project dependencies, then run:

```bash
pytest -q
```

The tests cover the core approval workflow, including:

- A model with complete evidence and required sign-offs can receive an internal permit under the configured test policy.
- Missing documentation causes denial.
- Critical governance gaps cause denial.
- Missing human sign-off causes denial.
- A version/material change triggers reassessment.
- OPA unavailability fails closed.
- The OPA HTTP integration contract is exercised with a test response.

The tests use controlled test fixtures and the local policy evaluator where appropriate. They do not prove that every possible regulatory scenario has been implemented correctly. A live OPA smoke test should also be performed when deploying the Docker Compose stack.

---

## 12. Generate and inspect reports

A sample report is included in:

```text
reports/sample_assessment_report.pdf
reports/sample_assessment_report.json
```

From the Reports page:

1. Select a model.
2. Generate the PDF and JSON report.
3. Download the generated files from the page.

Reports are intended to capture model details, Model Card review information, framework/control assessment results, evidence references, identified gaps, recommendations, reviewer comments and approval information available to the reporting workflow.

Treat the report as a point-in-time internal assessment record. Confirm the report contents and evidence references before sharing them. Do not present the report as an official certificate or regulator-issued decision.

---

## 13. Troubleshooting

### The browser cannot open `localhost:8501`

- Confirm that the Streamlit container or process is running.
- Check the terminal output for startup errors.
- Confirm that port `8501` is not already in use.
- With Docker, run `docker compose ps` and `docker compose logs app`.

### OPA is unavailable

- Confirm the OPA container is running: `docker compose ps`.
- Review OPA logs: `docker compose logs opa`.
- Confirm that `OPA_URL` points to the correct service and API path.
- In Docker Compose, use the hostname `opa`; when running locally, use `localhost`.
- Do not switch to local fallback unless you explicitly intend to run a development-only policy evaluation.

### The demo models are not appearing

Run:

```bash
python -m modelwatch
```

The seed routine does not overwrite an existing registry. If the database already contains model records, it will not insert the sample set again.

### Python cannot find the `modelwatch` package

Run commands from the project root — the directory containing the top-level `modelwatch/` package directory — and ensure the virtual environment is activated.

### Dependencies fail to install

- Confirm that you are using a supported Python version.
- Upgrade pip: `python -m pip install --upgrade pip`.
- Re-run: `pip install -r requirements.txt`.

---

## 14. Security, privacy and production readiness

This is a portfolio-quality functional MVP, not a production-hardened enterprise service. Do not place real confidential model documentation, personal data, security-sensitive evidence or regulated health information into an exposed demo deployment.

Before production use, implement and independently review at least:

1. Authentication and single sign-on.
2. Role-based access control for model owners, assessors, technical reviewers, compliance reviewers and administrators.
3. Tenant isolation if multiple organisations use the same service.
4. Secure session, CSRF and request protections.
5. TLS for network traffic.
6. Secrets management; do not commit credentials or API tokens.
7. Encryption at rest and appropriate key management.
8. Evidence upload controls, malware scanning and file-type validation.
9. Evidence provenance, integrity checks and controlled access.
10. Tamper-evident audit logging and protected log retention.
11. Database backups, restore tests and disaster recovery.
12. Database migrations and production concurrency testing.
13. Monitoring, alerting, structured logs and operational health checks.
14. Data retention, deletion and privacy procedures.
15. Accessibility and usability testing.
16. Threat modelling and independent security testing.
17. Legal and regulatory review of the control library and applicability logic.
18. Formal change management and approval for policy updates.

The current audit log is not cryptographically immutable. The current applicability logic is heuristic. The current control library is a starter library. These limitations must be addressed before relying on the platform for regulated operational decisions.

---

## 15. Suggested demonstration walkthrough

For a portfolio presentation or product demonstration:

1. Start ModelWatch using Docker Compose.
2. Open **Overview** and explain the model inventory.
3. Open **Model Registry** and inspect the three fictional systems.
4. Select **ClearPath Candidate Ranking** and explain why employment-related AI requires careful contextual assessment.
5. Open **Model Card Observatory** and point out missing or unverified disclosures.
6. Open **Regulatory Frameworks** and show how the control library is organised.
7. Open **Compliance Assessment**, review applicable controls and record evidence statuses and reviewer comments.
8. Open **Risk and Gap Analysis** and explain why evidence completion is not a legal compliance score.
9. Open **Deployment Approval**, record both sign-offs and evaluate the OPA policy.
10. Show how missing documentation, critical gaps or reassessment requirements can cause a denial.
11. Open **Reports** and download the internal assessment report.
12. Open **Audit Trail** and show the recorded workflow history.

A strong demonstration explains not only what the application does, but also what it deliberately does **not** claim to do: it does not turn a model's documentation into verified facts, does not assume every system is high-risk, and does not equate an internal policy permit with legal certification.

---

## 16. Known MVP limitations

The following are intentional boundaries of this first version and should be considered before extending it:

- The UI and workflow are designed for a local MVP, not a multi-user production deployment.
- Authentication and fine-grained role permissions are not implemented.
- Regulatory applicability is heuristic and requires reviewer confirmation.
- The included control libraries are selected examples, not exhaustive legal or standards coverage.
- Evidence is recorded as references or summaries; a complete evidence repository and provenance system are future work.
- The Model Card checks are completeness checks, not factual verification of provider claims.
- The audit log is append-only-style application history, not tamper-proof storage.
- The local policy fallback is for development and is not the OPA engine.
- A policy `PERMIT` is an internal approval result only.
- The application does not perform official conformity assessment or issue certifications.

---

## 17. Further development ideas

Potential next steps include:

- User accounts, organisation workspaces and reviewer roles.
- PostgreSQL with Alembic migrations.
- Evidence file storage with hashes, access permissions and provenance.
- Model version comparison and detailed change-impact reports.
- Scheduled reassessment reminders.
- Configurable risk taxonomies and approval workflows.
- Policy versioning, policy test suites and approval of policy changes.
- More comprehensive control libraries maintained by qualified reviewers.
- Exportable assessment packages for external auditors.
- API endpoints for controlled integrations with model development and deployment pipelines.
- Stronger audit integrity and report signatures.

---

## 18. Contributing and extending the project

For a local development change:

1. Create a branch or a separate working copy.
2. Make a focused change in the relevant module.
3. Add or update tests.
4. Run `pytest -q`.
5. Review the effect on model history, approval decisions and audit records.
6. Update documentation and control metadata where relevant.
7. Obtain appropriate governance review before changing deployment policy or regulatory interpretation.

Keep the separation between application workflow, regulatory control data and executable approval policy. This makes the system easier to test, maintain and extend.

---

## 19. License and intended use

No open-source license is included in this MVP package. Unless a separate license is added by the project owner, treat the source as an unlicensed project and obtain permission before redistributing or reusing it beyond applicable legal rights.

ModelWatch is intended for educational, prototyping and internal workflow demonstration purposes. It should not be used as the sole basis for deciding whether an AI system may lawfully be placed on the market or put into service.

---

**ModelWatch — make AI model governance visible, evidence-based and reviewable.**