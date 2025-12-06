from pydantic import BaseModel
from uuid import UUID
from typing import List
from datetime import datetime

class ReviewCreate(BaseModel):
    book_id: UUID
    rating: int
    title: str | None = None
    comment: str | None = None

class ReviewUpdate(BaseModel):
    rating: int | None = None
    title: str | None = None
    comment: str | None = None

class ReviewResponse(BaseModel):
    id: UUID
    book_id: UUID
    book_title: str | None = None
    user_id: UUID
    username: str | None = None
    rating: int
    title: str | None
    comment: str | None
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        orm_mode = True