from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, delete

from app.core.deps import get_db
from app.core.auth_admin import require_admin
from app.models.box import Box, BoxProduct
from app.models.product import Product
from app.schemas.admin import BoxCreate, BoxUpdate, BoxOut, BoxProductsPut2, BoxProductMapItem

router = APIRouter(prefix="/api/admin/boxes", tags=["admin-boxes"])

def split_tags(s: str) -> list[str]:
    if not s:
        return []
    return [t.strip() for t in s.split(",") if t.strip()]

def join_tags(tags: list[str]) -> str:
    return ",".join([t.strip() for t in tags if t and t.strip()])

@router.get("", response_model=list[BoxOut], dependencies=[Depends(require_admin)])
def list_boxes(
    q: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Box)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(Box.title.ilike(like))
    if tag:
        # oddiy MVP filter (occasion_tags string ichida bor-yo'qligi)
        stmt = stmt.where(Box.occasion_tags.ilike(f"%{tag.strip()}%"))
    items = db.execute(stmt.order_by(Box.title.asc())).scalars().all()
    # response_model BoxOut expects list[str]
    return [
        BoxOut(
            id=b.id,
            title=b.title,
            description=b.description or "",
            occasion_tags=split_tags(b.occasion_tags),
            image=b.image or "",
            min_selected=b.min_selected or 1,
            max_selected=None,
        )
        for b in items
    ]

@router.post("", response_model=BoxOut, dependencies=[Depends(require_admin)])
def create_box(payload: BoxCreate, db: Session = Depends(get_db)):
    exists = db.get(Box, payload.id)
    if exists:
        raise HTTPException(status_code=409, detail="Box id already exists")

    b = Box(
        id=payload.id,
        title=payload.title,
        description=payload.description or "",
        occasion_tags=join_tags(payload.occasion_tags),
        image=payload.image or "",
        min_selected=payload.min_selected,
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return BoxOut(
        id=b.id,
        title=b.title,
        description=b.description or "",
        occasion_tags=split_tags(b.occasion_tags),
        image=b.image or "",
        min_selected=b.min_selected or 1,
        max_selected=None,
    )

@router.get("/{box_id}", response_model=BoxOut, dependencies=[Depends(require_admin)])
def get_box(box_id: str, db: Session = Depends(get_db)):
    b = db.get(Box, box_id)
    if not b:
        raise HTTPException(status_code=404, detail="Box not found")
    return BoxOut(
        id=b.id,
        title=b.title,
        description=b.description or "",
        occasion_tags=split_tags(b.occasion_tags),
        image=b.image or "",
        min_selected=b.min_selected or 1,
        max_selected=None,
    )

@router.patch("/{box_id}", response_model=BoxOut, dependencies=[Depends(require_admin)])
def update_box(box_id: str, payload: BoxUpdate, db: Session = Depends(get_db)):
    b = db.get(Box, box_id)
    if not b:
        raise HTTPException(status_code=404, detail="Box not found")

    if payload.title is not None:
        b.title = payload.title
    if payload.description is not None:
        b.description = payload.description
    if payload.occasion_tags is not None:
        b.occasion_tags = join_tags(payload.occasion_tags)
    if payload.image is not None:
        b.image = payload.image
    if payload.min_selected is not None:
        b.min_selected = payload.min_selected

    db.commit()
    db.refresh(b)
    return BoxOut(
        id=b.id,
        title=b.title,
        description=b.description or "",
        occasion_tags=split_tags(b.occasion_tags),
        image=b.image or "",
        min_selected=b.min_selected or 1,
        max_selected=None,
    )

@router.delete("/{box_id}", dependencies=[Depends(require_admin)])
def delete_box(box_id: str, db: Session = Depends(get_db)):
    b = db.get(Box, box_id)
    if not b:
        raise HTTPException(status_code=404, detail="Box not found")
    db.delete(b)
    db.commit()
    return {"ok": True}

# ----- Box tarkibi (PUT: to'liq almashtirish) -----

@router.get("/{box_id}/products", dependencies=[Depends(require_admin)])
def get_box_products(box_id: str, db: Session = Depends(get_db)):
    b = db.execute(
        select(Box).options(selectinload(Box.products).selectinload(BoxProduct.product)).where(Box.id == box_id)
    ).scalars().first()
    if not b:
        raise HTTPException(status_code=404, detail="Box not found")

    # return {
    #     "box_id": b.id,
    #     "items": [
    #         {
    #             "product_id": bp.product_id,
    #             "default_selected": bool(bp.default_selected),
    #             "product": {
    #                 "id": bp.product.id,
    #                 "title": bp.product.title,
    #                 "price": bp.product.price,
    #                 "image": bp.product.image,
    #             },
    #         }
    #         for bp in b.products
    #     ],
    # }

    items = []
    for bp in b.products:
        if bp.product is None:
            # yetim mapping - vaqtincha skip
            continue
        items.append({
            "product_id": bp.product_id,
            "default_selected": bool(bp.default_selected),
            "product": {
                "id": bp.product.id,
                "title": bp.product.title,
                "price": bp.product.price,
                "image": bp.product.image,
            },
        })

    return {"box_id": b.id, "items": items}

@router.put("/{box_id}/products", dependencies=[Depends(require_admin)])
def put_box_products(box_id: str, payload: BoxProductsPut2, db: Session = Depends(get_db)):
    b = db.get(Box, box_id)
    if not b:
        raise HTTPException(status_code=404, detail="Box not found")

    # product_id lar mavjudligini tekshiramiz
    ids = [it.product_id for it in payload.items]
    if len(ids) != len(set(ids)):
        raise HTTPException(status_code=400, detail="Duplicate product_id in items")

    existing_products = db.execute(select(Product.id).where(Product.id.in_(ids))).scalars().all()
    if set(existing_products) != set(ids):
        raise HTTPException(status_code=400, detail="Some product_id not found")

    # Old mappinglarni tozalaymiz (ORM delete-orphan ishlasin)
    b.products.clear()
    db.flush()

    # Yangilarini qo'shamiz
    for it in payload.items:
        b.products.append(BoxProduct(product_id=it.product_id, default_selected=it.default_selected))

    db.commit()
    return {"ok": True, "count": len(payload.items)}