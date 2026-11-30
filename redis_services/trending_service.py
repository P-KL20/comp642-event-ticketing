"""Cumulative, since-reset popularity scoring with a Redis sorted set."""
from .client import get_redis_client

TRENDING_KEY = "trending:events"


def increment_event_view(event_id: int) -> float:
    """Increment one VALID view. Phase 4 must verify event existence first."""
    if type(event_id) is not int or event_id <= 0:
        raise ValueError("event_id must be a positive integer")
    return float(get_redis_client().zincrby(TRENDING_KEY, 1, str(event_id)))


def top_trending(limit: int = 10) -> list[dict]:
    """Highest scores first; scores are integers from 1-per-view increments."""
    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer")
    ranked = get_redis_client().zrevrange(
        TRENDING_KEY, 0, limit - 1, withscores=True
    )
    return [{"eventId": int(member), "views": int(score)}
            for member, score in ranked]