from __future__ import annotations

import hashlib
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_or_create_cart, require_positive_qty
from app.models import Cart, CartBox, CartBoxItem, Box, BoxProduct, Product
from app.schemas.cart import (
    CartAddBoxRequest,
    CartResponse,
    CartUpdateQtyRequest,
    CartBoxLine,
    CartProductLine,
)

router = APIRouter()

def _hash_config(box_id: str, product_ids: list[str]) -> str:
    normalized = ",".join(sorted(product_ids))
    raw = f"{box_id}|{normalized}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def _cart_to_schema(db: Session, cart: Cart) -> CartResponse:
    boxes = db.execute(select(CartBox).where(CartBox.cart_id == cart.id)).scalars().all()

    out_boxes: list[CartBoxLine] = []
    subtotal = 0

    for cb in boxes:
        box = db.get(Box, cb.box_id)
        title = box.title if box else cb.box_id

        items = db.execute(
            select(CartBoxItem, Product)
            .join(Product, Product.id == CartBoxItem.product_id)
            .where(CartBoxItem.cart_box_id == cb.id)
        ).all()

        selected_products = [
            CartProductLine(id=p.id, title=p.title, price=i.price_at_time)
            for i, p in items
        ]
        line_unit = sum(i.price_at_time for i, _p in items)
        line_total = line_unit * cb.qty

        subtotal += line_total
        out_boxes.append(
            CartBoxLine(
                id=cb.id,
                box_id=cb.box_id,
                title=title,
                qty=cb.qty,
                selected_products=selected_products,
                line_total=line_total,
            )
        )

    return CartResponse(
        items_count=len(out_boxes),
        subtotal=subtotal,
        total=subtotal,  # delivery/discount keyin qo'shiladi
        boxes=out_boxes,
    )

@router.get("/cart", response_model=CartResponse)
def get_cart(
    response: Response,
    db: Session = Depends(get_db),
    cart: Cart = Depends(get_or_create_cart),
):
    return _cart_to_schema(db, cart)

@router.post("/cart/boxes", response_model=CartResponse)
def add_box_to_cart(
    body: CartAddBoxRequest,
    response: Response,
    db: Session = Depends(get_db),
    cart: Cart = Depends(get_or_create_cart),
):
    require_positive_qty(body.qty)

    box = db.get(Box, body.box_id)
    if not box:
        raise HTTPException(status_code=404, detail="Box not found")

    # Boxga tegishli productlar ro'yxati (allowed)
    allowed_rows = db.execute(
        select(BoxProduct.product_id).where(BoxProduct.box_id == box.id)
    ).all()
    allowed = {r[0] for r in allowed_rows}

    selected = list(dict.fromkeys(body.selected_product_ids))  # unique, preserve order
    if any(pid not in allowed for pid in selected):
        raise HTTPException(status_code=400, detail="selected_product_ids contains invalid product for this box")

    if len(selected) < box.min_selected:
        raise HTTPException(status_code=400, detail=f"Select at least {box.min_selected} items")

    config_hash = _hash_config(box.id, selected)

    # Idempotent: shu config oldin bo'lsa qty oshiramiz
    existing = db.execute(
        select(CartBox).where(CartBox.cart_id == cart.id, CartBox.config_hash == config_hash)
    ).scalar_one_or_none()

    if existing:
        existing.qty += body.qty
        db.commit()
        return _cart_to_schema(db, cart)

    cb = CartBox(cart_id=cart.id, box_id=box.id, config_hash=config_hash, qty=body.qty)
    db.add(cb)
    db.flush()  # cb.id kerak

    # Snapshot prices
    prows = db.execute(select(Product).where(Product.id.in_(selected))).scalars().all()
    by_id = {p.id: p for p in prows}

    for pid in selected:
        p = by_id.get(pid)
        if not p:
            raise HTTPException(status_code=400, detail="Product not found")
        db.add(CartBoxItem(cart_box_id=cb.id, product_id=p.id, price_at_time=p.price))

    db.commit()
    return _cart_to_schema(db, cart)

@router.patch("/cart/boxes/{cart_box_id}", response_model=CartResponse)
def update_cart_box_qty(
    cart_box_id: int,
    body: CartUpdateQtyRequest,
    response: Response,
    db: Session = Depends(get_db),
    cart: Cart = Depends(get_or_create_cart),
):
    require_positive_qty(body.qty)
    cb = db.get(CartBox, cart_box_id)
    if not cb or cb.cart_id != cart.id:
        raise HTTPException(status_code=404, detail="Cart box not found")

    cb.qty = body.qty
    db.commit()
    return _cart_to_schema(db, cart)

@router.delete("/cart/boxes/{cart_box_id}", response_model=CartResponse)
def delete_cart_box(
    cart_box_id: int,
    response: Response,
    db: Session = Depends(get_db),
    cart: Cart = Depends(get_or_create_cart),
):
    cb = db.get(CartBox, cart_box_id)
    if not cb or cb.cart_id != cart.id:
        raise HTTPException(status_code=404, detail="Cart box not found")

    db.delete(cb)
    db.commit()
    return _cart_to_schema(db, cart)