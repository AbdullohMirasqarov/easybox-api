from __future__ import annotations

from uuid import UUID, uuid4
from fastapi import Header, Response, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.models.cart import Cart

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _is_valid_uuid(value: str) -> bool:
    try:
        UUID(value)
        return True
    except Exception:
        return False

def get_cart_id(
    response: Response,
    x_cart_id: str | None = Header(default=None, alias="X-Cart-Id"),
) -> str:
    # MVP: localStorage -> header. Agar yo'q bo'lsa yangi beramiz.
    if x_cart_id and _is_valid_uuid(x_cart_id):
        return x_cart_id

    new_id = str(uuid4())
    response.headers["X-Cart-Id"] = new_id
    return new_id

def get_or_create_cart(
    response: Response,
    db: Session = Depends(get_db),
    cart_id: str = Depends(get_cart_id),
) -> Cart:
    cart = db.get(Cart, cart_id)
    if cart is None:
        cart = Cart(id=cart_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
        # agar X-Cart-Id inputda yaroqsiz bo'lib yangisi yaratilgan bo'lsa header qaytadi
    return cart

def require_positive_qty(qty: int):
    if qty < 1 or qty > 999:
        raise HTTPException(status_code=400, detail="qty must be between 1 and 999")