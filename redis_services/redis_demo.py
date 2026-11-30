"""Independent Redis lifecycle demo against isolated Redis DB 14.

Source data below is a FIXTURE, not a PostgreSQL/MongoDB retrieval.
The actual three-database cold/hot request demo is a Phase 4 obligation.
"""
import os
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit, urlunsplit

from dotenv import load_dotenv


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    load_dotenv(root / ".env", override=False)
    source_url = os.getenv("REDIS_URL")
    if not source_url:
        raise RuntimeError("REDIS_URL is missing")
    url = urlsplit(source_url)
    os.environ["REDIS_URL"] = urlunsplit(url._replace(path="/14"))

    from .client import get_redis_client
    from . import (get_cached_event, set_cached_event,
                   invalidate_event_cache, increment_event_view, top_trending)

    client = get_redis_client()
    started = False
    try:
        assert client.ping()
        if client.dbsize() != 0:
            raise RuntimeError("Demo DB 14 is not empty. Inspect it; do not FLUSHDB.")
        started = True

        payload = {
            "eventId": 101,
            "title": "Phase 3 TEST FIXTURE - NOT REAL EVENT DATA",
            "category": "conference",
            "status": "published",
            "startTime": "2026-12-05T18:00:00Z",
            "venue": {"venueId": 1, "name": "Demo Venue"},
            "ticketTypes": [
                {"ticketTypeId": 11, "name": "Demo Ticket",
                 "price": "50.00", "available": 80}
            ],
            "content": {"description": "Only for standalone Redis testing",
                        "tags": ["demo"], "speakers": [],
                        "schedule": [], "reviews": []},
        }
        print("PASS Redis PING, isolated DB 14 empty")
        assert get_cached_event(101) is None
        print("PASS MISS before population")
        print("SOURCE = TEST FIXTURE (not a live database query)")
        set_cached_event(101, payload)
        ttl = client.ttl("cache:event:101:detail")
        assert 0 < ttl <= 120
        print(f"PASS cache populated with 120-second TTL (observed {ttl}s)")
        assert get_cached_event(101) == payload
        print("PASS HIT; payload equal to source fixture")

        # Mimic view counting after an independently validated event response.
        increment_event_view(101)  # corresponding to the cold read
        increment_event_view(101)  # corresponding to the warm read
        increment_event_view(103)
        increment_event_view(103)
        increment_event_view(103)
        increment_event_view(102)
        ranking = top_trending()
        assert ranking == [
            {"eventId": 103, "views": 3},
            {"eventId": 101, "views": 2},
            {"eventId": 102, "views": 1},
        ]
        assert client.ttl("trending:events") == -1
        print(f"PASS ranked trending sorted set: {ranking}")
        print("PASS trending key has no TTL")

        invalidate_event_cache(101)
        assert get_cached_event(101) is None
        assert top_trending() == ranking
        print("PASS invalidation removes cache only, not trending")

        set_cached_event(101, payload, ttl_seconds=2)
        sleep(2.2)
        assert get_cached_event(101) is None
        print("PASS short TTL expires and becomes a MISS")
        print("PASS Phase 3 independent Redis demo")
    finally:
        # Delete ONLY the keys created by this demo. Never FLUSHDB/FLUSHALL.
        if started:
            client.delete(
                "cache:event:101:detail", "trending:events"
            )
        client.close()


if __name__ == "__main__":
    main()