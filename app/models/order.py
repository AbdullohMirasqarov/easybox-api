from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cart_id: Mapped[str] = mapped_column(String(36), index=True)

    recipient_name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(50))

    delivery_type: Mapped[str] = mapped_column(String(50))     # pickup/courier/...
    payment_method: Mapped[str] = mapped_column(String(50))    # cash/click/...
    comment: Mapped[str] = mapped_column(String(500), default="")

    subtotal: Mapped[int] = mapped_column(Integer, default=0)
    total: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(50), default="created")

    items: Mapped[list["OrderBox"]] = relationship(back_populates="order", cascade="all, delete-orphan")

class OrderBox(Base):
    __tablename__ = "order_boxes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), index=True)
    box_id: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(200))
    qty: Mapped[int] = mapped_column(Integer, default=1)
    line_total: Mapped[int] = mapped_column(Integer, default=0)

    order: Mapped["Order"] = relationship(back_populates="items")
    products: Mapped[list["OrderBoxItem"]] = relationship(back_populates="order_box", cascade="all, delete-orphan")

class OrderBoxItem(Base):
    __tablename__ = "order_box_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_box_id: Mapped[int] = mapped_column(ForeignKey("order_boxes.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(200))
    price: Mapped[int] = mapped_column(Integer)

    order_box: Mapped["OrderBox"] = relationship(back_populates="products")