"""Phase 0 connection checks for the three project databases."""

import os
from pathlib import Path

import psycopg
import pymongo
import redis
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"

if not ENV_FILE.is_file():
    raise FileNotFoundError(
        "Missing .env. Copy .env.example to .env and configure it."
    )

load_dotenv(dotenv_path=ENV_FILE)

required = ["DATABASE_URL", "MONGO_URL", "REDIS_URL"]
missing = [name for name in required if not os.getenv(name)]

if missing:
    raise RuntimeError(
        f"Missing environment variables: {', '.join(missing)}"
    )

# PostgreSQL
with psycopg.connect(
    os.environ["DATABASE_URL"],
    connect_timeout=5,
) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)

print("PASS: PostgreSQL connection and SELECT 1")

# MongoDB
with pymongo.MongoClient(
    os.environ["MONGO_URL"],
    serverSelectionTimeoutMS=5000,
) as connection:
    result = connection.admin.command("ping")
    assert result["ok"] == 1

print("PASS: MongoDB connection and ping")

# Redis
connection = redis.Redis.from_url(
    os.environ["REDIS_URL"],
    socket_connect_timeout=5,
    socket_timeout=5,
)

try:
    assert connection.ping()
finally:
    connection.close()

print("PASS: Redis connection and PING")
print("All three application-level connection checks passed.")