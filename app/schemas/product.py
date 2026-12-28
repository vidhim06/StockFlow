from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    price: float
    stock_quantity: int
    description: str


class Product(ProductCreate):
    product_id: int