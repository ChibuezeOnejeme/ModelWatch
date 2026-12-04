import sqlite3, json
from datetime import datetime, timezone
from .config import DB_PATH

SCHEMA = '''
CREATE TABLE IF NOT EXISTS models (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, version TEXT NOT NULL,
 developer TEXT NOT NULL, model_type TEXT NOT NULL, purpose TEXT NOT NULL,
 intended_users TEXT, deployment_context TEXT, capabilities TEXT, limitations TEXT,
 training_data TEXT, evaluation_results TEXT, known_risks TEXT, risk_classification TEXT,
 jurisdiction TEXT, organisation_role TEXT, deployment_status TEXT DEFAULT 'Not assessed',
 model_card TEXT NOT NULL DEFAULT '{}', archived INTEGER DEFAULT 0,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL, needs_reassessment INTEGER DEFAULT 0,
 UNIQUE(name, version));
CREATE TABLE IF NOT EXISTS assessments (
 id INTEGER PRIMARY KEY AUTOINCREMENT, model_id INTEGER NOT NULL, framework TEXT NOT NULL,
 control_id TEXT NOT NULL, applicable INTEGER NOT NULL, status TEXT NOT NULL,
 evidence TEXT, reviewer_comment TEXT, remediation TEXT, assessed_by TEXT,
 assessed_at TEXT NOT NULL, FOREIGN KEY(model_id) REFERENCES models(id));
CREATE TABLE IF NOT EXISTS approvals (
 id INTEGER PRIMARY KEY AUTOINCREMENT, model_id INTEGER NOT NULL, decision TEXT NOT NULL,
 reasons TEXT NOT NULL, technical_signoff INTEGER NOT NULL, compliance_signoff INTEGER NOT NULL,
 reviewer TEXT NOT NULL, policy_mode TEXT NOT NULL, created_at TEXT NOT NULL,
 FOREIGN KEY(model_id) REFERENCES models(id));
CREATE TABLE IF NOT EXISTS audit_log (
 id INTEGER PRIMARY KEY AUTOINCREMENT, entity_type TEXT NOT NULL, entity_id INTEGER,
 action TEXT NOT NULL, actor TEXT NOT NULL, details TEXT NOT NULL, created_at TEXT NOT NULL);
'''

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')

def connect():
    conn=sqlite3.connect(DB_PATH); conn.row_factory=sqlite3.Row; conn.execute('PRAGMA foreign_keys=ON'); return conn

def init_db():
    with connect() as c: c.executescript(SCHEMA)

def audit(entity_type, entity_id, action, actor='demo.reviewer', details=None):
    with connect() as c:
        c.execute('INSERT INTO audit_log(entity_type,entity_id,action,actor,details,created_at) VALUES(?,?,?,?,?,?)',
                  (entity_type,entity_id,action,actor,json.dumps(details or {}, default=str),now()))

def rows(sql, params=()):
    with connect() as c: return [dict(r) for r in c.execute(sql,params).fetchall()]
