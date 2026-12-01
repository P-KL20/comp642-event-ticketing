# Tests for the Redis integration: cache-aside, invalidation, trending, Redis outages
# Uses Redis logical DB 13 (set up in conftest.py), cleared before every test

import redis

from app import config
from app.services import event_detail
from app.services import trending as trending_service
from redis_services.client import get_redis_client


def get_event(client, event_id: int):
    return client.get(f"/events/{event_id}")


def views(event_id: int) -> int:
    score = get_redis_client().zscore("trending:events", str(event_id))
    return int(score or 0)


def redis_down(*args, **kwargs):
    raise redis.ConnectionError("simulated Redis outage")


# ---------- Cache-aside: GET /events/{id} ----------

def test_cache_miss_then_hit_same_body(client):
    first = get_event(client, 101)
    second = get_event(client, 101)
    assert first.headers["X-Cache"] == "MISS"
    assert second.headers["X-Cache"] == "HIT"
    assert first.json() == second.json()


def test_cached_entry_has_ttl(client):
    get_event(client, 101)
    ttl = get_redis_client().ttl("cache:event:101:detail")
    assert 0 < ttl <= config.CACHE_TTL_SECONDS


def test_unknown_event_not_cached_or_counted(client):
    assert get_event(client, 999).status_code == 404
    assert get_redis_client().exists("cache:event:999:detail") == 0
    assert views(999) == 0


# ---------- Trending ----------

def test_views_counted_on_miss_and_hit(client):
    for _ in range(3):  # 1 MISS + 2 HITs
        get_event(client, 102)
    assert views(102) == 3


def test_trending_ranking_with_titles(client):
    for event_id, count in [(103, 3), (101, 2), (102, 1)]:
        for _ in range(count):
            get_event(client, event_id)
    body = client.get("/trending").json()
    assert [(e["eventId"], e["views"]) for e in body] == [(103, 3), (101, 2), (102, 1)]
    assert [e["rank"] for e in body] == [1, 2, 3]
    assert all(e["title"] for e in body)  # enriched from PostgreSQL


def test_trending_returns_top_ten_only(client):
    for event_id in range(101, 113):  # 12 events viewed
        get_event(client, event_id)
    assert len(client.get("/trending").json()) == 10


def test_trending_empty_when_no_views(client):
    assert client.get("/trending").json() == []


def test_trending_limit_validation(client):
    assert client.get("/trending", params={"limit": 0}).status_code == 422
    assert client.get("/trending", params={"limit": 11}).status_code == 422


# ---------- Invalidation after writes ----------

def test_purchase_invalidates_cache(client):
    get_event(client, 101)
    assert get_event(client, 101).headers["X-Cache"] == "HIT"
    order = client.post("/orders", json={
        "userId": 1, "eventId": 101, "items": [{"ticketTypeId": 1011, "quantity": 1}],
    })
    assert order.status_code == 201
    assert get_event(client, 101).headers["X-Cache"] == "MISS"


def test_failed_purchase_keeps_cache(client):
    get_event(client, 102)
    order = client.post("/orders", json={
        "userId": 1, "eventId": 102, "items": [{"ticketTypeId": 1021, "quantity": 2}],
    })
    assert order.status_code == 409
    assert get_event(client, 102).headers["X-Cache"] == "HIT"


def test_review_invalidates_cache_and_shows_new_review(client):
    get_event(client, 105)
    client.post("/events/105/reviews", json={"userId": 1, "rating": 5, "comment": "Fresh review"})
    response = get_event(client, 105)
    assert response.headers["X-Cache"] == "MISS"
    assert response.json()["content"]["reviews"][-1]["comment"] == "Fresh review"


# ---------- Redis outages ----------

def test_event_detail_falls_back_when_redis_down(client, monkeypatch):
    for name in ("get_cached_event", "set_cached_event", "increment_event_view"):
        monkeypatch.setattr(event_detail, name, redis_down)
    response = get_event(client, 101)
    assert response.status_code == 200
    assert response.headers["X-Cache"] == "BYPASS"
    assert response.json()["eventId"] == 101


def test_purchase_succeeds_when_redis_down(client, monkeypatch):
    monkeypatch.setattr(event_detail, "invalidate_event_cache", redis_down)
    order = client.post("/orders", json={
        "userId": 1, "eventId": 101, "items": [{"ticketTypeId": 1011, "quantity": 1}],
    })
    assert order.status_code == 201


def test_trending_unavailable_when_redis_down(client, monkeypatch):
    monkeypatch.setattr(trending_service, "top_trending", redis_down)
    assert client.get("/trending").status_code == 503


