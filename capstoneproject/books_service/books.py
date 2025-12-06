from fastapi import HTTPException, Depends, Header
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import Book, Category
from .schemas import BookCreate, BookResponse, BookStockUpdate, CategoryResponse
from .cache import cache_book, get_cached_book, cache_book_list, get_cached_book_list
from .pubsub import publish_book_created, publish_book_updated, publish_stock_low

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_book(payload: BookCreate, db: Session):
    if db.query(Book).filter(Book.isbn == payload.isbn).first():
        raise HTTPException(400, "ISBN already exists")

    book = Book(**payload.dict())
    db.add(book)
    db.commit()
    db.refresh(book)

    cache_book(str(book.id), BookResponse.from_orm(book).dict())
    publish_book_created(str(book.id))
    return book

def update_stock(book_id: str, payload: BookStockUpdate, secret: str):
    INTERNAL_SECRET = "my_internal_secret"
    if secret != INTERNAL_SECRET:
        raise HTTPException(403, "Forbidden")

    db = SessionLocal()
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    if book.stock_quantity + payload.quantity_change < 0:
        raise HTTPException(400, "Insufficient stock")

    book.stock_quantity += payload.quantity_change
    db.commit()
    db.refresh(book)

    cache_book(str(book.id), BookResponse.from_orm(book).dict())

    if book.stock_quantity < 10:
        publish_stock_low(str(book.id))

    return book