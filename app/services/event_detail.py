# Combines PostgreSQL + MongoDB into the contract's event detail response
# This is the UNCACHED path
# Redis will wrap around it after implementation, and the benchmark calls it directly

from app.services import content as content_service
from app.services import events as event_service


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