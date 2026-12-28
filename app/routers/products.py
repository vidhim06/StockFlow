from fastapi import APIRouter
from app.schemas.product import Product, ProductCreate
from app.services import product_service

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", status_code=201)
def create_product(product: ProductCreate):
    return product_service.create_product(product)


@router.get("/")
def get_all_products():
    return product_service.get_all_products()


@router.get("/{product_id}")
def get_product(product_id: int):
    return product_service.get_product_by_id(product_id)


@router.put("/{product_id}")
def update_product(product_id: int, updated_product: Product):
    return product_service.update_product(product_id, updated_product)


@router.delete("/{product_id}")
def delete_product(product_id: int):
    return product_service.delete_product(product_id)