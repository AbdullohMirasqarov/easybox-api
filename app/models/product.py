from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base

class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)  # so'm
    image: Mapped[str] = mapped_column(String(500), default="")