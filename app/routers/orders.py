from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import select, delete

from app.core.telegram import send_telegram
from app.core.deps import get_db, get_or_create_cart
from app.models import Cart, CartBox, CartBoxItem, Box, Product, Order, OrderBox, OrderBoxItem
from app.schemas.order import CreateOrderRequest, CreateOrderResponse

router = APIRouter()

@router.post("/orders", response_model=CreateOrderResponse)
def create_order(
    body: CreateOrderRequest,
    response: Response,
    db: Session = Depends(get_db),
    cart: Cart = Depends(get_or_create_cart),
):
    cart_boxes = db.execute(select(CartBox).where(CartBox.cart_id == cart.id)).scalars().all()
    if not cart_boxes:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # Totals backendda qat'iy hisob
    subtotal = 0

    order = Order(
        cart_id=cart.id,
        recipient_name=body.recipient_name,
        phone=body.phone,
        delivery_type=body.delivery_type,
        payment_method=body.payment_method,
        comment=body.comment,
        status="created",
        subtotal=0,
        total=0,
    )
    db.add(order)
    db.flush()  # order.id kerak

    for cb in cart_boxes:
        box = db.get(Box, cb.box_id)
        box_title = box.title if box else cb.box_id

        items = db.execute(
            select(CartBoxItem, Product)
            .join(Product, Product.id == CartBoxItem.product_id)
            .where(CartBoxItem.cart_box_id == cb.id)
        ).all()

        unit_total = sum(ci.price_at_time for ci, _p in items)
        line_total = unit_total * cb.qty
        subtotal += line_total

        ob = OrderBox(
            order_id=order.id,
            box_id=cb.box_id,
            title=box_title,
            qty=cb.qty,
            line_total=line_total,
        )
        db.add(ob)
        db.flush()

        for ci, p in items:
            db.add(OrderBoxItem(
                order_box_id=ob.id,
                product_id=p.id,
                title=p.title,
                price=ci.price_at_time,
            ))

    order.subtotal = subtotal
    order.total = subtotal  # keyin delivery/discount
    db.commit()

    # Cart clear (eng qulay)
    # CartBox cascade delete orqali CartBoxItem ham ketadi
    db.execute(delete(CartBox).where(CartBox.cart_id == cart.id))
    db.commit()

    # Order haqida chiroyli message
    lines = []
    lines.append("🛍 <b>YANGI BUYURTMA</b>")
    lines.append(f"🆔 <b>Order ID:</b> #{order.id}")
    lines.append("")
    lines.append(f"👤 <b>Ism:</b> {order.recipient_name}")
    lines.append(f"📞 <b>Telefon:</b> <a href='tel:{order.phone}'>{order.phone}</a>")
    lines.append(f"🚚 <b>Yetkazib berish:</b> {order.delivery_type}")
    lines.append(f"💳 <b>To'lov:</b> {order.payment_method}")

    if order.comment:
        lines.append(f"💬 <b>Izoh:</b> {order.comment}")

    lines.append("")
    lines.append("📦 <b>Boxlar:</b>")

    for ob in order.items:
        lines.append("")
        lines.append(f"🔹 <b>{ob.title}</b> × {ob.qty}")
        
        for prod in ob.products:
            lines.append(f"   • {prod.title} — {prod.price:,} so'm")

        lines.append(f"   ➜ <b>Jami (box):</b> {ob.line_total:,} so'm")

    lines.append("")
    lines.append(f"💰 <b>UMUMIY:</b> {order.total:,} so'm")

    message = "\n".join(lines)

    send_telegram(message)

    return CreateOrderResponse(order_id=order.id, status=order.status, total=order.total)


@router.get("/admin/orders/", response_model=list[CreateOrderResponse])
def list_orders(db: Session = Depends(get_db)):
    """Get all orders. Admin uchun. Id bo'yicha sortlanadi"""
    orders = db.execute(select(Order).order_by(Order.id.desc())).scalars().all()
    return [
        CreateOrderResponse(order_id=o.id, status=o.status, total=o.total)
        for o in orders
    ]