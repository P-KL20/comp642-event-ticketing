# Top trending events
# view scores from Redis + event info from PostgreSQL

from app.db import pg
from app.services.events import iso_utc
from redis_services import top_trending


def get_trending(limit: int = 10) -> list[dict]:
    """Highest-viewed events first, enriched with titles from PostgreSQL."""
    ranked = top_trending(limit) # Redis: [{"eventId": 103, "views": 3},...] highest first
    if not ranked:
        return []

    ids = [r["eventId"] for r in ranked]
    with pg() as conn:
        rows = conn.execute(
            """
            SELECT e.event_id, e.title, e.category, e.start_time, v.name AS venue_name
            FROM events e
            JOIN venues v ON v.venue_id = e.venue_id
            WHERE e.event_id = ANY(%s)
            """,
            (ids,),
        ).fetchall()
    events = {row["event_id"]: row for row in rows}


    results = []
    for r in ranked: # keep Redis ranking order
        event = events.get(r["eventId"])
        
        if event is None:
            continue # in Redis but no longer in PostgreSQL: skip it
        results.append({
            "rank": len(results) + 1,
            "eventId": r["eventId"],
            "title": event["title"],
            "category": event["category"],
            "startTime": iso_utc(event["start_time"]),
            "venue": event["venue_name"],
            "views": r["views"],
        })
    return results



