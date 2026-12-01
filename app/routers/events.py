# HTTP routes for events

from fastapi import APIRouter, HTTPException, Path, Query, Response
from app.services import content as content_service
from typing import Literal
from app.services import events as event_service
from pydantic import BaseModel, ConfigDict, Field
from app.services import users as user_service
from app.services import event_detail as detail_service

router = APIRouter(prefix="/events", tags=["events"])

# established event categories
Category = Literal[
    "conference", "concert", "sporting_event",
    "university_event", "workshop", "community_event",
]


@router.get("") # events/ only
def get_events(
    category: Category | None = None,
    venue_id: int | None = Query(default=None, alias="venueId", gt=0),
):
    return event_service.list_events(category=category, venue_id=venue_id) # browse published events


@router.get("/{event_id}/content") # flexible content from MongoDB
def get_content(event_id: int = Path(gt=0)):
    """Flexible event content from MongoDB (description, tags, speakers, reviews...)."""
    doc = content_service.get_event_content(event_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="No content found for this event.")
    return doc

class ReviewCreate(BaseModel):
    """Shape of the JSON body for POST /events/{id}/reviews."""
    model_config = ConfigDict(str_strip_whitespace=True)

    userId: int = Field(gt=0)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=1000)


@router.post("/{event_id}/reviews", status_code=201)
def create_review(body: ReviewCreate, event_id: int = Path(gt=0)):
    """Check user + event in PostgreSQL, then save the review in MongoDB."""
    if not event_service.event_exists(event_id):
        raise HTTPException(status_code=404, detail="Event not found.")
    if not user_service.user_exists(body.userId):
        raise HTTPException(status_code=404, detail="User not found.")

    review = content_service.add_review(event_id, body.userId, body.rating, body.comment)
    if review is None:
        raise HTTPException(status_code=404, detail="No content document for this event.")
    
    detail_service.invalidate_event(event_id)  # new review must show up in GET /events/{id}
    return {"eventId": event_id, **review}

@router.get("/{event_id}")
def get_event_detail(response: Response, event_id: int = Path(gt=0)):
    """Full event detail: Redis cache, else PostgreSQL + MongoDB. Counts a trending view."""
    detail, cache_status = detail_service.get_event_detail_cached(event_id) 
    if detail is None:
        raise HTTPException(status_code=404, detail="Event not found.")
    response.headers["X-Cache"] = cache_status
    return detail


