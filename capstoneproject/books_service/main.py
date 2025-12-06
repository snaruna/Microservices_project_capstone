from fastapi import FastAPI, Depends, HTTPException, Header, Query
from sqlalchemy.orm import Session
from typing import List
from .database import Base, engine
from .models import Book, Category
from .schemas import BookCreate, BookResponse, CategoryResponse, BookStockUpdate
from .books import create_book, update_stock, get_db
from .cache import cache_categories, get_cached_categories

app = FastAPI(title="Books Service", version="1.0")
Base.metadata.create_all(bind=engine)

@app.post("/api/v1/books", response_model=BookResponse, status_code=201)
def add_book(payload: BookCreate, db: Session = Depends(get_db)):
    return create_book(payload, db)

@app.get("/api/v1/books", response_model=List[BookResponse])
def list_books(page: int = 1, limit: int = 20, category: str | None = None, author: str | None = None,
               search: str | None = None, min_price: float | None = None, max_price: float | None = None,
               sort_by: str = "title", sort_order: str = "asc", db: Session = Depends(get_db)):

    query = db.query(Book)

    if category:
        query = query.filter(Book.category == category)
    if author:
        query = query.filter(Book.author == author)
    if search:
        query = query.filter(Book.title.ilike(f"%{search}%") | Book.description.ilike(f"%{search}%"))
    if min_price is not None:
        query = query.filter(Book.price >= min_price)
    if max_price is not None:
        query = query.filter(Book.price <= max_price)

    if sort_by in ["title", "price", "published_date"]:
        column = getattr(Book, sort_by)
        if sort_order == "desc":
            column = column.desc()
        query = query.order_by(column)

    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    return items

@app.get("/api/v1/books/{book_id}", response_model=BookResponse)
def get_book(book_id: str, db: Session = Depends(get_db)):
    cached = get_cached_book(book_id)
    if cached:
        return cached

    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    return BookResponse.from_orm(book)

@app.put("/api/v1/books/{book_id}", response_model=BookResponse)
def update_book(book_id: str, payload: BookCreate, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    cache_book(str(book.id), BookResponse.from_orm(book).dict())
    publish_book_updated(str(book.id))
    return book

@app.delete("/api/v1/books/{book_id}", status_code=204)
def delete_book(book_id: str, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, "Book not found")
    db.delete(book)
    db.commit()
    return

@app.get("/api/v1/books/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    cached = get_cached_categories("categories:all")
    if cached:
        return cached

    categories = db.query(Category).all()
    data = [CategoryResponse(id=c.id, name=c.name, description=c.description, book_count=db.query(Book).filter(Book.category==c.name).count()) for c in categories]
    cache_categories("categories:all", [c.dict() for c in data])
    return data

@app.patch("/api/v1/books/{book_id}/stock", response_model=BookResponse)
def patch_stock(book_id: str, payload: BookStockUpdate, x_internal_secret: str = Header(...)):
    return update_stock(book_id, payload, x_internal_secret)