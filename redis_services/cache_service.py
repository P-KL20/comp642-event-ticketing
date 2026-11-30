"""Cache-aside primitives; source DB retrieval belongs to Phase 4."""
import json

from .client import get_redis_client


def _key(event_id: int) -> str:
    if type(event_id) is not int or event_id <= 0:
        raise ValueError("event_id must be a positive integer")
    return f"cache:event:{event_id}:detail"


def get_cached_event(event_id: int) -> dict | None:
    """Return cached event JSON, or None on a missing/invalid cached entry."""
    key = _key(event_id)
    client = get_redis_client()
    value = client.get(key)
    if value is None:
        return None
    try:
        payload = json.loads(value)
    except (TypeError, ValueError):
        client.delete(key)
        return None
    if not isinstance(payload, dict) or type(payload.get("eventId")) is not int or payload["eventId"] != event_id:
        client.delete(key)
        return None
    return payload


def set_cached_event(
    event_id: int, event_payload: dict, ttl_seconds: int = 120
) -> None:
    """Atomically write JSON and TTL with a single Redis SET EX operation."""
    key = _key(event_id)
    if type(ttl_seconds) is not int or ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be a positive integer")
    if (not isinstance(event_payload, dict)
            or type(event_payload.get("eventId")) is not int
            or event_payload["eventId"] != event_id):
        raise ValueError("event_payload.eventId must match event_id")
    encoded = json.dumps(event_payload, ensure_ascii=False, allow_nan=False)
    get_redis_client().set(key, encoded, ex=ttl_seconds)


def invalidate_event_cache(event_id: int) -> None:
    """Delete only the selected event's cached details (never trending data)."""
    get_redis_client().delete(_key(event_id))