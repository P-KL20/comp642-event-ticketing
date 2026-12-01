# Shared pytest setup: point the app at the test databases, not'ticketing'

import os

import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from app import config
from app.db import mongo_db, pg
from app.main import app

from urllib.parse import urlsplit, urlunsplit
from redis_services.client import get_redis_client

TEST_DB = "ticketing_api_test"


@pytest.fixture(scope="session", autouse=True)
def use_test_databases():
    original = (config.DATABASE_URL, config.MONGO_DB, os.environ.get("DATABASE_URL"))
    test_url = make_conninfo(config.DATABASE_URL, dbname=TEST_DB)

    config.DATABASE_URL = test_url # used by app/db.py
    os.environ["DATABASE_URL"] = test_url # used by Phone's purchase_tickets()
    config.MONGO_DB = TEST_DB # used by mongo_db()
    
    # Redis: switch to logical DB 13;  phone's tests use 14 and 15
    original_redis_url = os.environ.get("REDIS_URL")
    os.environ["REDIS_URL"] = urlunsplit(urlsplit(os.environ["REDIS_URL"])._replace(path="/13"))
    get_redis_client.cache_clear()  # forget any client already connected to DB 0
    assert get_redis_client().connection_pool.connection_kwargs["db"] == 13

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
        

    if original_redis_url is None:
        os.environ.pop("REDIS_URL", None)
    else:
        os.environ["REDIS_URL"] = original_redis_url
    get_redis_client.cache_clear()


@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture(autouse=True)
def clean_redis():
    client = get_redis_client()
    client.delete("trending:events", *client.scan_iter("cache:event:*"))
    yield