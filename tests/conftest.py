import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest
from app import create_app


@pytest.fixture
def app(tmp_path):
    db_file = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DB_FILE": str(db_file)})
    yield app


@pytest.fixture
def client(app):
    return app.test_client()
