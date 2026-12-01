# Combines PostgreSQL + MongoDB into the contract's event detail response
# This is the UNCACHED path
# Redis will wrap around it after implementation, and the benchmark calls it directly

from app.services import content as content_service
from app.services import events as event_service

import redis
from app import config
from redis_services import get_cached_event, increment_event_view, set_cached_event, invalidate_event_cache



def build_event_detail(event_id: int) -> dict | None:
    """Return the combined event detail, or None if the event doesn't exist in PostgreSQL."""
    event = event_service.get_event(event_id)  # PostgreSQL (source of truth)
    if event is None:
        return None

    doc = content_service.get_event_content(event_id)  # MongoDB
    if doc is not None:
        doc.pop("eventId", None)    # already in the top level
        doc.pop("eventType", None)  # same as "category"
    event["content"] = doc
    return event


def get_event_detail_cached(event_id: int) -> tuple[dict | None, str]: # added after redis implement
    """Cache-aside read using all three databases.

    Returns (detail, cache_status). cache_status is "HIT", "MISS", or
    "BYPASS" (Redis unavailable, served straight from PostgreSQL + MongoDB).
    """
    redis_ok = True

    # 1. Check Redis
    try:
        cached = get_cached_event(event_id)
    except redis.RedisError:
        cached, redis_ok = None, False

    if cached is not None:
        detail, status = cached, "HIT"
    else:
        # 2. Cache miss: route to PostgreSQL + MongoDB
        detail = build_event_detail(event_id)
        if detail is None:
            return None, "MISS"  # unknown event: nothing cached, no trending increment
        status = "MISS" if redis_ok else "BYPASS"

        # 3. Store in Redis
        if redis_ok:
            try:
                set_cached_event(event_id, detail, config.CACHE_TTL_SECONDS)
            except redis.RedisError:
                redis_ok = False

    # 4. Count a valid view (on both HIT and MISS)
    if redis_ok:
        try:
            increment_event_view(event_id)
        except redis.RedisError:
            pass

    return detail, status

def invalidate_event(event_id: int) -> None:
    """Drop an event's cached detail after a successful write.

    A Redis outage must never fail a write that already committed; the
    120-second TTL bounds how long a stale copy can survive.
    """
    try:
        invalidate_event_cache(event_id)
    except redis.RedisError:
        pass

