from fastapi import HTTPException, Depends, Header
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import Order, OrderItem
from .schemas import OrderCreate, OrderResponse, OrderStatusUpdate, OrderItemResponse
from .cache import cache_order, get_cached_order, cache_user_orders, get_cached_user_orders
from .pubsub import publish_order_created, publish_order_completed, publish_order_cancelled

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_order(payload: OrderCreate, user_id: str, db: Session):
    if not payload.items:
        raise HTTPException(400, "Order must have items")

    total_amount = 0
    order_items = []

    for item in payload.items:
        # Here you would normally call Books Service to get price and stock
        price = 50.0  # placeholder
        subtotal = price * item.quantity
        total_amount += subtotal
        order_items.append(OrderItem(
            book_id=item.book_id,
            quantity=item.quantity,
            price_at_purchase=price,
            subtotal=subtotal
        ))

    order = Order(user_id=user_id, total_amount=total_amount, status="pending", items=order_items)
    db.add(order)
    db.commit()
    db.refresh(order)

    cache_order(str(order.id), OrderResponse.from_orm(order).dict())
    publish_order_created(str(order.id))

    return order

def update_order_status(order_id: str, payload: OrderStatusUpdate, db: Session, user_role: str = "user"):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")

    # Admin or internal can change
    if user_role != "admin":
        if order.status == "completed" or order.status == "cancelled":
            raise HTTPException(400, "Cannot modify completed/cancelled order")

    order.status = payload.status
    db.commit()
    db.refresh(order)

    cache_order(str(order.id), OrderResponse.from_orm(order).dict())

    if payload.status == "completed":
        publish_order_completed(str(order.id))
    elif payload.status == "cancelled":
        publish_order_cancelled(str(order.id))

    return order