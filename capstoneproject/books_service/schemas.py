from pydantic import BaseModel
from uuid import UUID
from datetime import date, datetime
from decimal import Decimal

class BookCreate(BaseModel):
    title: str
    author: str
    isbn: str
    description: str | None
    price: Decimal
    stock_quantity: int | None = 0
    category: str | None
    publisher: str | None
    published_date: date | None

class BookResponse(BookCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime | None

    class Config:
        orm_mode = True

class CategoryResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    book_count: int | None = 0

    class Config:
        orm_mode = True

class BookStockUpdate(BaseModel):
    quantity_change: int