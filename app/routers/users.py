# HTTP routes for users

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field
from app.services import users as user_service
from app.services import orders as order_service


router = APIRouter(prefix="/users", tags=["users"])


class UserCreate(BaseModel):
    """Shape of the JSON body for POST /users."""
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@router.post("", status_code=201)
def create_user(body: UserCreate):
    try:
        return user_service.create_user(body.name, body.email)
    except user_service.EmailTakenError:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    

@router.get("/{user_id}/orders")
def get_user_orders(user_id: int = Path(gt=0)):
    try:
        return order_service.list_user_orders(user_id)
    except order_service.UserNotFoundError:
        raise HTTPException(status_code=404, detail="User not found.")