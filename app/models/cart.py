from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

class Cart(Base):
    __tablename__ = "carts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)  # UUID string

    boxes: Mapped[list["CartBox"]] = relationship(back_populates="cart", cascade="all, delete-orphan")

class CartBox(Base):
    __tablename__ = "cart_boxes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cart_id: Mapped[str] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"), index=True)
    box_id: Mapped[str] = mapped_column(ForeignKey("boxes.id"), index=True)
    config_hash: Mapped[str] = mapped_column(String(64), index=True)
    qty: Mapped[int] = mapped_column(Integer, default=1)

    cart: Mapped["Cart"] = relationship(back_populates="boxes")
    items: Mapped[list["CartBoxItem"]] = relationship(back_populates="cart_box", cascade="all, delete-orphan")

class CartBoxItem(Base):
    __tablename__ = "cart_box_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cart_box_id: Mapped[int] = mapped_column(ForeignKey("cart_boxes.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"), index=True)
    price_at_time: Mapped[int] = mapped_column(Integer, nullable=False)  # snapshot

    cart_box: Mapped["CartBox"] = relationship(back_populates="items")