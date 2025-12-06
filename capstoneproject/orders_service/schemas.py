from pydantic import BaseModel
from uuid import UUID
from typing import List
from decimal import Decimal
from datetime import datetime

class OrderItemCreate(BaseModel):
    book_id: UUID
    quantity: int

class OrderCreate(BaseModel):
    items: List[OrderItemCreate]

class OrderItemResponse(BaseModel):
    id: UUID
    book_id: UUID
    book_title: str | None
    quantity: int
    price_at_purchase: Decimal
    subtotal: Decimal

    class Config:
        orm_mode = True

class OrderResponse(BaseModel):
    id: UUID
    user_id: UUID
    status: str
    items: List[OrderItemResponse]
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime | None

    class Config:
        orm_mode = True

class OrderStatusUpdate(BaseModel):
    status: str