import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import modelwatch.config as config
from modelwatch.database import init_db

@pytest.fixture(autouse=True)
def isolated_db(tmp_path,monkeypatch):
    monkeypatch.setattr(config,'DB_PATH',tmp_path/'test.db')
    import modelwatch.database as db
    monkeypatch.setattr(db,'DB_PATH',tmp_path/'test.db')
    init_db()
