"""Real Redis integration tests using isolated Redis database 15.

Requires Docker Redis running. DB 15 must be empty at test start.
Never run against production or overwrite unrelated Redis data.
"""
import os
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit, urlunsplit

import pytest
import redis
from dotenv import load_dotenv

from redis_services import cache_service, trending_service


@pytest.fixture(scope="module")
def isolated_client():
    root = Path(__file__).resolve().parents[2]
    load_dotenv(root / ".env", override=False)
    url = os.getenv("REDIS_URL")
    if not url:
        pytest.fail("REDIS_URL is missing")
    test_url = urlunsplit(urlsplit(url)._replace(path="/15"))
    client = redis.Redis.from_url(
        test_url, decode_responses=True, socket_connect_timeout=3,
        socket_timeout=3,
    )
    started = False
    try:
        assert client.ping()
        if client.dbsize() != 0:
            pytest.fail("Isolated Redis DB 15 is not empty; inspect before testing")
        started = True
        yield client
    finally:
        if started:
            client.delete(
                *[f"cache:event:{i}:detail" for i in range(101, 115)],
                "trending:events",
            )
        client.close()


@pytest.fixture(autouse=True)
def use_isolated_redis(monkeypatch, isolated_client):
    monkeypatch.setattr(cache_service, "get_redis_client", lambda: isolated_client)
    monkeypatch.setattr(trending_service, "get_redis_client", lambda: isolated_client)
    isolated_client.delete(
        *[f"cache:event:{i}:detail" for i in range(101, 115)],
        "trending:events",
    )
    yield


def fixture_event(event_id=101):
    return {"eventId": event_id, "title": "Test Fixture", "content": {"tags": []}}


def test_cache_miss_populate_hit_and_ttl(isolated_client):
    assert cache_service.get_cached_event(101) is None
    item = fixture_event()
    cache_service.set_cached_event(101, item)
    assert isolated_client.type("cache:event:101:detail") == "string"
    assert 0 < isolated_client.ttl("cache:event:101:detail") <= 120
    assert cache_service.get_cached_event(101) == item


def test_expiration(isolated_client):
    cache_service.set_cached_event(101, fixture_event(), ttl_seconds=2)
    sleep(2.2)
    assert cache_service.get_cached_event(101) is None


def test_invalidate_one_event_only(isolated_client):
    cache_service.set_cached_event(101, fixture_event(101))
    cache_service.set_cached_event(102, fixture_event(102))
    cache_service.invalidate_event_cache(101)
    assert cache_service.get_cached_event(101) is None
    assert cache_service.get_cached_event(102) == fixture_event(102)


def test_invalid_json_is_removed(isolated_client):
    isolated_client.set("cache:event:101:detail", "broken-json", ex=120)
    assert cache_service.get_cached_event(101) is None
    assert isolated_client.exists("cache:event:101:detail") == 0


def test_trending_scores_and_order(isolated_client):
    for eid in [101, 102, 101, 103, 103, 103]:
        trending_service.increment_event_view(eid)
    assert trending_service.top_trending() == [
        {"eventId": 103, "views": 3},
        {"eventId": 101, "views": 2},
        {"eventId": 102, "views": 1},
    ]
    assert isolated_client.type("trending:events") == "zset"
    assert isolated_client.ttl("trending:events") == -1


def test_top_ten_limit():
    for eid in range(101, 113):
        for _ in range(eid - 100):
            trending_service.increment_event_view(eid)
    top = trending_service.top_trending()
    assert len(top) == 10
    assert [x["eventId"] for x in top] == list(range(112, 102, -1))
    assert [x["views"] for x in top] == list(range(12, 2, -1))


def test_trending_unchanged_after_cache_invalidation():
    trending_service.increment_event_view(101)
    cache_service.set_cached_event(101, fixture_event())
    cache_service.invalidate_event_cache(101)
    assert trending_service.top_trending() == [{"eventId": 101, "views": 1}]


def test_input_validation():
    for bad in (0, -1, True, "101"):
        with pytest.raises(ValueError):
            cache_service.get_cached_event(bad)
        with pytest.raises(ValueError):
            trending_service.increment_event_view(bad)
    with pytest.raises(ValueError):
        cache_service.set_cached_event(101, fixture_event(102))
    with pytest.raises(ValueError):
        cache_service.set_cached_event(101, fixture_event(), ttl_seconds=0)
    with pytest.raises(ValueError):
        trending_service.top_trending(0)