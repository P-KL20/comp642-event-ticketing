# PostgreSQL reads for the event catalog

from datetime import datetime, timezone

from app.db import pg


def iso_utc(value: datetime) -> str:
    """Format a timestamp as the contract's ISO 8601 UTC string, e.g. 2026-12-05T18:00:00Z."""
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def list_events(category: str | None = None, venue_id: int | None = None) -> list[dict]: #two optional filters unused at default
    """Return published events, optionally filtered by category and/or venue."""
    sql = """
        SELECT e.event_id, e.title, e.category, e.status, e.start_time,
               v.venue_id, v.name AS venue_name, v.city
        FROM events e
        JOIN venues v ON v.venue_id = e.venue_id 
        WHERE e.status = 'published'
          AND (%(category)s::text IS NULL OR e.category = %(category)s)
          AND (%(venue_id)s::bigint IS NULL OR e.venue_id = %(venue_id)s)
        ORDER BY e.start_time, e.event_id
    """
    with pg() as conn:
        rows = conn.execute(sql, {"category": category, "venue_id": venue_id}).fetchall()

    return [
        {
            "eventId": row["event_id"],
            "title": row["title"],
            "category": row["category"],
            "status": row["status"],
            "startTime": iso_utc(row["start_time"]),
            "venue": {
                "venueId": row["venue_id"],
                "name": row["venue_name"],
                "city": row["city"],
            },
        }
        for row in rows
    ]

def event_exists(event_id: int) -> bool:
    with pg() as conn:
        row = conn.execute("SELECT 1 FROM events WHERE event_id = %s", (event_id,)).fetchone()
    return row is not None

def get_event(event_id: int) -> dict | None:
    """Return one event with its venue and ticket types, or None if it doesn't exist."""
    with pg() as conn:
        event = conn.execute(
            """
            SELECT e.event_id, e.title, e.category, e.status, e.start_time,
                   v.venue_id, v.name AS venue_name, v.city
            FROM events e
            JOIN venues v ON v.venue_id = e.venue_id
            WHERE e.event_id = %s
            """,
            (event_id,),
        ).fetchone()
        if event is None:
            return None

        tickets = conn.execute(
            """
            SELECT ticket_type_id, name, price, capacity - sold_count AS available
            FROM ticket_types
            WHERE event_id = %s
            ORDER BY price, ticket_type_id
            """,
            (event_id,),
        ).fetchall()

    return {
        "eventId": event["event_id"],
        "title": event["title"],
        "category": event["category"],
        "status": event["status"],
        "startTime": iso_utc(event["start_time"]),
        "venue": {
            "venueId": event["venue_id"],
            "name": event["venue_name"],
            "city": event["city"],
        },
        "ticketTypes": [
            {
                "ticketTypeId": t["ticket_type_id"],
                "name": t["name"],
                "price": format(t["price"], ".2f"),
                "available": t["available"],
            }
            for t in tickets
        ],
    }