# Shared pytest setup: point the app at the test databases, not'ticketing'

import os

import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from app import config
from app.db import mongo_db, pg
from app.main import app

TEST_DB = "ticketing_api_test"


@pytest.fixture(scope="session", autouse=True)
def use_test_databases():
    original = (config.DATABASE_URL, config.MONGO_DB, os.environ.get("DATABASE_URL"))
    test_url = make_conninfo(config.DATABASE_URL, dbname=TEST_DB)

    config.DATABASE_URL = test_url         # used by app/db.py
    os.environ["DATABASE_URL"] = test_url  # used by Phone's purchase_tickets()
    config.MONGO_DB = TEST_DB              # used by mongo_db()

    # Safety check: refuse to run unless both test databases are seeded
    try:
        with pg() as conn:
            events = conn.execute("SELECT COUNT(*) AS n FROM events").fetchone()["n"]
    except Exception:
        events = 0
    if events != 15 or mongo_db().event_content.count_documents({}) != 15:
        pytest.fail("Test databases not ready. Run: bash scripts/reset_api_test_db.sh")

    yield

    config.DATABASE_URL, config.MONGO_DB, env_url = original
    if env_url is None:
        os.environ.pop("DATABASE_URL", None)
    else:
        os.environ["DATABASE_URL"] = env_url


@pytest.fixture
def client():
    return TestClient(app)