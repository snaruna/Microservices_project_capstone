from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import Review
from .schemas import ReviewCreate, ReviewResponse, ReviewUpdate
from .cache import cache_book_reviews, get_cached_book_reviews, cache_review_summary, get_cached_review_summary, cache_user_reviews, get_cached_user_reviews
from .pubsub import publish_review_created, publish_review_updated, publish_review_deleted

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_review(payload: ReviewCreate, user_id: str, db: Session):
    existing = db.query(Review).filter(Review.book_id==payload.book_id, Review.user_id==user_id).first()
    if existing:
        raise HTTPException(400, "User already reviewed this book")

    review = Review(
        book_id=payload.book_id,
        user_id=user_id,
        rating=payload.rating,
        title=payload.title,
        comment=payload.comment
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    cache_book_reviews(str(payload.book_id), 1, [ReviewResponse.from_orm(review).dict()])
    publish_review_created(str(review.id))
    return review