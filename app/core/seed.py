from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.models.product import Product
from app.models.box import Box, BoxProduct

def seed_if_empty():
    db: Session = SessionLocal()
    try:
        has_any = db.execute(select(Product.id).limit(1)).first()
        if has_any:
            return

        # Products
        p1 = Product(id="p1", title="Soat", price=120_000, image="/static/img/watch.jpg")
        p2 = Product(id="p2", title="Uzuk", price=60_000, image="/static/img/ring.jpg")
        p3 = Product(id="p3", title="Gul", price=45_000, image="/static/img/flowers.jpg")
        p4 = Product(id="p4", title="Shokolad", price=35_000, image="/static/img/choco.jpg")
        p5 = Product(id="p5", title="Otkritka", price=10_000, image="/static/img/card.jpg")
        db.add_all([p1, p2, p3, p4, p5])

        # Boxes
        b1 = Box(
            id="box_8m_1",
            title="8-mart Classic",
            description="8-mart uchun klassik sovg'a to'plami",
            occasion_tags="8-mart",
            image="/static/img/box1.jpg",
            min_selected=1,
        )
        b2 = Box(
            id="box_14f_1",
            title="14-fevral Romantic",
            description="Romantik sovg'a to'plami",
            occasion_tags="14-fevral",
            image="/static/img/box2.jpg",
            min_selected=1,
        )
        db.add_all([b1, b2])

        db.add_all([
            BoxProduct(box_id=b1.id, product_id=p1.id, default_selected=True),
            BoxProduct(box_id=b1.id, product_id=p3.id, default_selected=True),
            BoxProduct(box_id=b1.id, product_id=p5.id, default_selected=True),

            BoxProduct(box_id=b2.id, product_id=p2.id, default_selected=True),
            BoxProduct(box_id=b2.id, product_id=p4.id, default_selected=True),
            BoxProduct(box_id=b2.id, product_id=p5.id, default_selected=True),
        ])

        db.commit()
    finally:
        db.close()