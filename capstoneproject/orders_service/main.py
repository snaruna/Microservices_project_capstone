from fastapi import FastAPI, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from .database import Base, engine
from .models import Order
from .schemas import OrderCreate, OrderResponse, OrderStatusUpdate
from .orders import create_order, update_order_status, get_db
from .cache import cache_user_orders, get_cached_user_orders

app = FastAPI(title="Orders Service", version="1.0")
Base.metadata.create_all(bind=engine)

@app.post("/api/v1/orders", response_model=OrderResponse, status_code=201)
def add_order(payload: OrderCreate, db: Session = Depends(get_db), user_id: str = "550e8400-e29b-41d4-a716-446655440000"):
    return create_order(payload, user_id, db)

@app.get("/api/v1/orders", response_model=List[OrderResponse])
def list_orders(page: int = 1, limit: int = 20, status: str | None = None, db: Session = Depends(get_db), user_id: str = "550e8400-e29b-41d4-a716-446655440000"):
    cached = get_cached_user_orders(user_id, page)
    if cached:
        return cached

    query = db.query(Order).filter(Order.user_id == user_id)
    if status:
        query = query.filter(Order.status == status)

    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    cache_user_orders(user_id, page, [OrderResponse.from_orm(o).dict() for o in items])
    return items

@app.get("/api/v1/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, db: Session = Depends(get_db)):
    cached = get_cached_order(order_id)
    if cached:
        return cached

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")

    return OrderResponse.from_orm(order)

@app.patch("/api/v1/orders/{order_id}/status", response_model=OrderResponse)
def patch_order_status(order_id: str, payload: OrderStatusUpdate, db: Session = Depends(get_db), user_role: str = "admin"):
    return update_order_status(order_id, payload, db, user_role)

@app.delete("/api/v1/orders/{order_id}", response_model=OrderResponse)
def cancel_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")

    if order.status != "pending":
        raise HTTPException(400, "Cannot cancel order")

    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    publish_order_cancelled(str(order.id))
    return order