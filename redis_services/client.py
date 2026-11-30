"""Shared, lazy Redis client for Phase 3; uses local .env settings."""
from functools import lru_cache
import os
from pathlib import Path

import redis
from dotenv import load_dotenv


@lru_cache(maxsize=1)
def get_redis_client() -> redis.Redis:
    root = Path(__file__).resolve().parents[1]
    load_dotenv(root / ".env", override=False)
    url = os.getenv("REDIS_URL")
    if not url:
        raise RuntimeError("REDIS_URL is missing from the environment")
    return redis.Redis.from_url(
        url,
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )