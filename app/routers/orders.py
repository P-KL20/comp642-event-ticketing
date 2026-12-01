# HTTP routes for orders (purchasing)

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from purchase.service import PurchaseError, purchase_tickets
from app.services import event_detail as detail_service

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderItem(BaseModel):
    ticketTypeId: int = Field(gt=0)
    quantity: int = Field(gt=0, le=20)


class OrderCreate(BaseModel):
    """Shape of the JSON body for POST /orders."""
    userId: int = Field(gt=0)
    eventId: int = Field(gt=0)
    items: list[OrderItem] = Field(min_length=1)


# Phone's PurchaseError codes -> HTTP status codes
ERROR_STATUS = {
    "invalid_user": 404,
    "invalid_event": 404,
    "invalid_items": 422,
    "invalid_ticket_type": 422,
    "insufficient_inventory": 409,
    "database_error": 500,
}


@router.post("", status_code=201)
def create_order(body: OrderCreate):
    try:
        result = purchase_tickets(
            user_id=body.userId,
            event_id=body.eventId,
            items=[item.model_dump() for item in body.items],
        )
    except PurchaseError as error:
        status = ERROR_STATUS.get(error.code, 500)
        raise HTTPException(status_code=status, detail={"code": error.code, "message": str(error)})

    detail_service.invalidate_event(body.eventId)  # only after the SQL transaction COMMITTED
    return result

