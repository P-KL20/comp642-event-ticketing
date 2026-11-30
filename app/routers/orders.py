# HTTP routes for orders (purchasing)

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from purchase.service import PurchaseError, purchase_tickets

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
        return purchase_tickets(
            user_id=body.userId,
            event_id=body.eventId,
            items=[item.model_dump() for item in body.items],
        )
    except PurchaseError as error:
        status = ERROR_STATUS.get(error.code, 500)
        raise HTTPException(status_code=status, detail={"code": error.code, "message": str(error)})