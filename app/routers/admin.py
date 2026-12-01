# HTTP routes for admins

from typing import Literal

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.routers.events import Category
from app.services import admin as admin_service
from app.services import event_detail as detail_service
from decimal import Decimal

router = APIRouter(prefix="/admin", tags=["admin"])

Status = Literal["draft", "published", "cancelled", "completed"]


class EventCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    eventId: int = Field(gt=0)
    venueId: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    category: Category
    startTime: AwareDatetime
    status: Status = "draft"


class EventUpdate(BaseModel):
    """All fields optional. Category is NOT editable: MongoDB eventType must match it."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    venueId: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    startTime: AwareDatetime | None = None
    status: Status | None = None


@router.post("/events", status_code=201)
def create_event(body: EventCreate):
    try:
        return admin_service.create_event(
            event_id=body.eventId, venue_id=body.venueId, title=body.title,
            category=body.category, start_time=body.startTime, status=body.status,
        )
    except admin_service.ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except admin_service.NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.patch("/events/{event_id}")
def update_event(body: EventUpdate, event_id: int = Path(gt=0)):
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    try:
        event = admin_service.update_event(event_id, changes)
    except admin_service.NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    detail_service.invalidate_event(event_id) # only after the UPDATE is committed
    return event


class TicketTypeCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    capacity: int = Field(gt=0, le=100000)


class TicketTypeUpdate(BaseModel):
    """All fields optional. sold_count is NOT editable: only purchases change it."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    capacity: int | None = Field(default=None, gt=0, le=100000)


@router.post("/events/{event_id}/ticket-types", status_code=201)
def create_ticket_type(body: TicketTypeCreate, event_id: int = Path(gt=0)):
    try:
        ticket = admin_service.create_ticket_type(event_id, body.name, body.price, body.capacity)
    except admin_service.ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except admin_service.NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    detail_service.invalidate_event(event_id)  # only after the INSERT committed
    return ticket


@router.patch("/ticket-types/{ticket_type_id}")
def update_ticket_type(body: TicketTypeUpdate, ticket_type_id: int = Path(gt=0)):
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    try:
        ticket = admin_service.update_ticket_type(ticket_type_id, changes)
    except admin_service.ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except admin_service.NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    detail_service.invalidate_event(ticket["eventId"]) # only after the UPDATE committed
    return ticket

@router.get("/events/{event_id}/inventory")
def get_inventory(event_id: int = Path(gt=0)):
    """Monitor ticket inventory for one event."""
    try:
        return admin_service.get_inventory(event_id)
    except admin_service.NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/sales")
def get_sales(min_revenue: Decimal | None = Query(default=None, alias="minRevenue", ge=0)):
    """Ticket sales and revenue per event. ?minRevenue=300 keeps only events above it."""
    return admin_service.get_sales(min_revenue)


@router.get("/analytics")
def get_analytics():
    """Monthly revenue, top customers, and most viewed events."""
    return admin_service.get_analytics()

