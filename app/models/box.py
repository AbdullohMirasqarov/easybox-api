from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.product import Product  # faqat type-check uchun

class Box(Base):
    __tablename__ = "boxes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(2000), default="")
    occasion_tags: Mapped[str] = mapped_column(String(500), default="")  # "8-mart,14-fevral"
    image: Mapped[str] = mapped_column(String(500), default="")
    min_selected: Mapped[int] = mapped_column(Integer, default=1)

    products: Mapped[list["BoxProduct"]] = relationship(back_populates="box", cascade="all, delete-orphan")

class BoxProduct(Base):
    __tablename__ = "box_products"

    box_id: Mapped[str] = mapped_column(ForeignKey("boxes.id", ondelete="CASCADE"), primary_key=True)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)

    default_selected: Mapped[bool] = mapped_column(Boolean, default=True)

    box: Mapped["Box"] = relationship(back_populates="products")
    product: Mapped["Product"] = relationship()