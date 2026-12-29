from pydantic import BaseModel, Field, ConfigDict


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    price: float = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    description: str | None = None


class ProductUpdate(ProductCreate):
    pass


class ProductResponse(ProductCreate):
    product_id: int

    model_config = ConfigDict(from_attributes=True)