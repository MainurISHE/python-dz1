from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Product
from src.schema import ProductSchema


product_router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@product_router.get("/", response_model=List[ProductSchema])
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()


@product_router.get("/{id}", response_model=ProductSchema)
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.get(Product, id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@product_router.post("/", response_model=ProductSchema)
def create_product(
    product: ProductSchema,
    db: Session = Depends(get_db)
):
    new_product = Product(**product.model_dump(exclude_unset=True))

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


@product_router.put("/{id}", response_model=ProductSchema)
def update_product(
    id: int,
    product: ProductSchema,
    db: Session = Depends(get_db)
):
    db_product = db.get(Product, id)

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    for key, value in product.model_dump(exclude_unset=True).items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)

    return db_product


@product_router.delete("/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.get(Product, id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {"message": "product has been deleted"}