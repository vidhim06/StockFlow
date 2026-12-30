from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy import UniqueConstraint

class OrderDB(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    product_id = Column(
        Integer,
        ForeignKey("products.product_id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)

    status = Column(String(20), nullable=False, default="placed")

    created_at = Column(DateTime, server_default=func.now())
    idempotency_key = Column(String(100), unique=True, nullable=True)