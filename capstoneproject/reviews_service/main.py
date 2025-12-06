from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .database import Base, engine
from .models import Review
from .schemas import ReviewCreate, ReviewResponse, ReviewUpdate
from .reviews import create_review, get_db

app = FastAPI(title="Reviews Service", version="1.0")
Base.metadata.create_all(bind=engine)

@app.post("/api/v1/reviews", response_model=ReviewResponse, status_code=201)
def add_review(payload: ReviewCreate, db: Session = Depends(get_db), user_id: str = "550e8400-e29b-41d4-a716-446655440000"):
    return create_review(payload, user_id, db)

@app.get("/api/v1/reviews/book/{book_id}", response_model=List[ReviewResponse])
def get_book_reviews(book_id: str, page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    # Implementation of pagination, filter by rating, sort_by etc. can be added
    return db.query(Review).filter(Review.book_id==book_id).all()