import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ["DATABASE_PATH"] = str(ROOT / "database" / "test_app.db")
os.environ["SECRET_KEY"] = "test-secret"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    import importlib
    import config
    import backend.database as database

    config.DATABASE_PATH = db_path
    database.config.DATABASE_PATH = db_path
    import app as app_module

    importlib.reload(app_module)
    application = app_module.app
    application.config["TESTING"] = True
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()


def register_and_login(client, email="student@example.com", password="Password1"):
    client.post("/api/auth/register", json={"name": "Student User", "email": email, "password": password})
    return client.post("/api/auth/login", json={"email": email, "password": password})
