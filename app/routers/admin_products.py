from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.deps import get_db
from app.core.auth_admin import require_admin
from app.models.product import Product
from app.schemas.admin import ProductCreate, ProductUpdate, ProductOut

router = APIRouter(prefix="/api/admin/products", tags=["admin-products"])

@router.get("", response_model=list[ProductOut], dependencies=[Depends(require_admin)])
def list_products(
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Product)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(Product.title.ilike(like))
    items = db.execute(stmt.order_by(Product.title.asc())).scalars().all()
    return items

@router.post("", response_model=ProductOut, dependencies=[Depends(require_admin)])
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    exists = db.get(Product, payload.id)
    if exists:
        raise HTTPException(status_code=409, detail="Product id already exists")

    p = Product(id=payload.id, title=payload.title, price=payload.price, image=payload.image or "")
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@router.get("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_admin)])
def get_product(product_id: str, db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return p

@router.patch("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_admin)])
def update_product(product_id: str, payload: ProductUpdate, db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")

    if payload.title is not None:
        p.title = payload.title
    if payload.price is not None:
        p.price = payload.price
    if payload.image is not None:
        p.image = payload.image

    db.commit()
    db.refresh(p)
    return p

@router.delete("/{product_id}", dependencies=[Depends(require_admin)])
def delete_product(product_id: str, db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(p)
    db.commit()
    return {"ok": True}