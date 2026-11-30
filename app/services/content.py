# MongoDB reads for flexible event content

from app.db import mongo_db

from datetime import datetime, timezone
from app.services.events import iso_utc

def get_event_content(event_id: int) -> dict | None:
    """Return the event_content document for one event, or None if there isn't one."""
    return mongo_db().event_content.find_one(
        {"eventId": event_id}, # filter: match this event
        {"_id": 0}, # projection: hide Mongo's internal _id
    )
    
def add_review(event_id: int, user_id: int, rating: int, comment: str) -> dict | None:
    """Append a review to the event's MongoDB document. Returns None if there is no document."""
    review = {
        "userId": user_id,
        "rating": rating,
        "comment": comment,
        "createdAt": iso_utc(datetime.now(timezone.utc)),
    }
    result = mongo_db().event_content.update_one(
        {"eventId": event_id},
        {"$push": {"reviews": review}},
    )
    if result.matched_count == 0:
        return None
    return review