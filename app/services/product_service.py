from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.product import ProductDB
from app.schemas.product import ProductCreate, ProductUpdate

import json
import redis
from app.redis_client import redis_client


def create_product(db: Session, product: ProductCreate):
    new_product = ProductDB(**product.model_dump())

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product



def get_all_products(db: Session):
    return db.query(ProductDB).all()


def get_product_by_id(db: Session, product_id: int):
    product = db.query(ProductDB).filter(
        ProductDB.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product

def get_product_by_id_cached(db: Session, product_id: int):

    cache_key = f"product:{product_id}"

    try:
        cached_product = redis_client.get(cache_key)

        if cached_product:
            return json.loads(cached_product)

    except redis.RedisError:
        pass

    product = get_product_by_id(db, product_id)

    product_data = {
        "product_id": product.product_id,
        "name": product.name,
        "price": product.price,
        "stock_quantity": product.stock_quantity,
        "description": product.description
    }

    try:
        redis_client.setex(
            cache_key,
            300,
            json.dumps(product_data)
        )
    except redis.RedisError:
        pass

    return product_data

def invalidate_product_cache(product_id: int):
    try:
        redis_client.delete(f"product:{product_id}")
    except redis.RedisError:
        pass


def update_product(db: Session, product_id: int, updated_product: ProductUpdate):
    product = get_product_by_id(db, product_id)

    product.name = updated_product.name
    product.price = updated_product.price
    product.stock_quantity = updated_product.stock_quantity
    product.description = updated_product.description

    db.commit()
    invalidate_product_cache(product_id)
    db.refresh(product)

    return product


def delete_product(db: Session, product_id: int):
    product = get_product_by_id(db, product_id)

    db.delete(product)
    db.commit()
    invalidate_product_cache(product_id)

    return {"message": "Product deleted successfully"}