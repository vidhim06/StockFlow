from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from app.models.product import ProductDB
from app.models.order import OrderDB
from app.schemas.order import OrderCreate
from app.services.product_service import invalidate_product_cache

ALLOWED_STATUS_TRANSITIONS = {
    "placed": ["processing", "cancelled"],
    "processing": ["shipped", "cancelled"],
    "shipped": ["delivered"],
    "delivered": [],
    "cancelled": []
}

def create_order(db: Session, order: OrderCreate, idempotency_key: str):
    try:
        existing_order = db.query(OrderDB).filter(
            OrderDB.idempotency_key == idempotency_key
        ).first()

        if existing_order:
            if (
                existing_order.product_id != order.product_id
                or existing_order.quantity != order.quantity
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key already used with different order details"
                )

            return existing_order

        product = db.query(ProductDB).filter(
            ProductDB.product_id == order.product_id
        ).with_for_update().first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        if product.stock_quantity < order.quantity:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        total_price = product.price * order.quantity
        product.stock_quantity -= order.quantity

        new_order = OrderDB(
            product_id=order.product_id,
            quantity=order.quantity,
            total_price=total_price,
            status="placed",
            idempotency_key=idempotency_key
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        invalidate_product_cache(order.product_id)

        return new_order

    except IntegrityError:
        db.rollback()

        existing_order = db.query(OrderDB).filter(
            OrderDB.idempotency_key == idempotency_key
        ).first()

        if existing_order:
            if (
                existing_order.product_id != order.product_id
                or existing_order.quantity != order.quantity
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key already used with different order details"
                )

            return existing_order

        raise HTTPException(
            status_code=409,
            detail="Duplicate order request"
        )

    except Exception:
        db.rollback()
        raise


def get_all_orders(db: Session):
    return db.query(OrderDB).all()


def get_order_by_id(db: Session, order_id: int):

    order = db.query(OrderDB).filter(
        OrderDB.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

def update_order_status(db: Session, order_id: int, new_status: str):
    try:
        order = db.query(OrderDB).filter(
            OrderDB.order_id == order_id
        ).with_for_update().first()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        allowed_statuses = ALLOWED_STATUS_TRANSITIONS[order.status]

        if new_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot change order status from {order.status} to {new_status}"
            )

        order.status = new_status

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise

def cancel_order(db: Session, order_id: int):
    try:
        order = db.query(OrderDB).filter(
            OrderDB.order_id == order_id
        ).with_for_update().first()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=400,
                detail="Order is already cancelled"
            )
        if "cancelled" not in ALLOWED_STATUS_TRANSITIONS.get(order.status, []):
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot cancel an order with status {order.status}"
                )
        product = db.query(ProductDB).filter(
            ProductDB.product_id == order.product_id
        ).with_for_update().first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        product.stock_quantity += order.quantity
        order.status = "cancelled"

        db.commit()
        invalidate_product_cache(order.product_id)
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise