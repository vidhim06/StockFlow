from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.product import ProductDB
from app.schemas.product import ProductCreate, ProductUpdate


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
        raise HTTPException(status_code=404, detail="Product not found")

    return product


def update_product(db: Session, product_id: int, updated_product: ProductUpdate):
    product = get_product_by_id(db, product_id)

    product.name = updated_product.name
    product.price = updated_product.price
    product.stock_quantity = updated_product.stock_quantity
    product.description = updated_product.description

    db.commit()
    db.refresh(product)

    return product


def delete_product(db: Session, product_id: int):
    product = get_product_by_id(db, product_id)

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}