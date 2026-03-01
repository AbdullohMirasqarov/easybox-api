from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models import Box, BoxProduct, Product
from app.schemas.box import BoxListResponse, BoxListItem, BoxDetailResponse, BoxProductItem

router = APIRouter()

def _split_tags(s: str) -> list[str]:
    return [t.strip() for t in (s or "").split(",") if t.strip()]

@router.get("/boxes", response_model=BoxListResponse)
def list_boxes(db: Session = Depends(get_db)):
    boxes = db.execute(select(Box)).scalars().all()

    items: list[BoxListItem] = []
    for b in boxes:
        # starting_price = default_selected itemlar yig'indisi
        q = (
            select(BoxProduct, Product)
            .join(Product, Product.id == BoxProduct.product_id)
            .where(BoxProduct.box_id == b.id)
        )
        rows = db.execute(q).all()
        starting = sum(prod.price for bp, prod in rows if bp.default_selected)
        items.append(
            BoxListItem(
                id=b.id,
                title=b.title,
                occasion_tags=_split_tags(b.occasion_tags),
                image=b.image,
                starting_price=starting,
            )
        )

    return BoxListResponse(items=items, total=len(items))

@router.get("/boxes/{box_id}", response_model=BoxDetailResponse)
def get_box(box_id: str, db: Session = Depends(get_db)):
    box = db.get(Box, box_id)
    if not box:
        raise HTTPException(status_code=404, detail="Box not found")

    q = (
        select(BoxProduct, Product)
        .join(Product, Product.id == BoxProduct.product_id)
        .where(BoxProduct.box_id == box.id)
    )
    rows = db.execute(q).all()

    products = [
        BoxProductItem(
            id=prod.id,
            title=prod.title,
            price=prod.price,
            image=prod.image,
            default_selected=bp.default_selected,
        )
        for bp, prod in rows
    ]

    return BoxDetailResponse(
        id=box.id,
        title=box.title,
        description=box.description,
        occasion_tags=_split_tags(box.occasion_tags),
        images=[box.image] if box.image else [],
        min_selected=box.min_selected,
        products=products,
    )