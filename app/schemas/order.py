from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderResponse(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    total_price: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)