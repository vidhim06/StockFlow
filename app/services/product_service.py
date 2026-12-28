from app.schemas.product import Product, ProductCreate
from fastapi import HTTPException

products = []
next_product_id = 1


def create_product(product: ProductCreate):
    global next_product_id

    new_product = Product(
        product_id=next_product_id,
        **product.model_dump()
    )

    products.append(new_product)
    next_product_id += 1

    return new_product


def get_all_products():
    return products


def get_product_by_id(product_id: int):
    for product in products:
        if product.product_id == product_id:
            return product

    raise HTTPException(status_code=404, detail="Product not found")


def update_product(product_id: int, updated_product: Product):
    for index, product in enumerate(products):
        if product.product_id == product_id:
            products[index] = updated_product
            return updated_product

    raise HTTPException(status_code=404, detail="Product not found")


def delete_product(product_id: int):
    for product in products:
        if product.product_id == product_id:
            products.remove(product)
            return {"message": "Product deleted successfully"}

    raise HTTPException(status_code=404, detail="Product not found")