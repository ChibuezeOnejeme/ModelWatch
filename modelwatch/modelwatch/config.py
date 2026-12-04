from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "modelwatch" / "data"
CONTROLS_DIR = ROOT / "modelwatch" / "controls"
POLICY_FILE = ROOT / "modelwatch" / "policies" / "approval.rego"
DB_PATH = Path(os.getenv("MODELWATCH_DB", ROOT / "modelwatch.db"))
OPA_URL = os.getenv("OPA_URL", "http://opa:8181/v1/data/modelwatch/decision")
POLICY_MODE = os.getenv("MODELWATCH_POLICY_MODE", "opa").lower()
