from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Product
from src.schema import ProductCreate, ProductRead, ProductUpdate 

product_router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

@product_router.get("/", response_model=List[ProductRead]) # Используем Read
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@product_router.post("/", response_model=ProductRead)
def create_product(
    product: ProductCreate, # Используем Create
    db: Session = Depends(get_db)
):
    # model_dump() создаст словарь только с полями из ProductCreate
    new_product = Product(**product.model_dump()) 
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@product_router.put("/{id}", response_model=ProductRead)
def update_product(
    id: int, 
    product: ProductUpdate, # Используем Update
    db: Session = Depends(get_db)
):
    db_product = db.get(Product, id)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    # exclude_unset=True важно для PUT/PATCH, чтобы не затереть данные дефолтами
    update_data = product.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)
    return db_product