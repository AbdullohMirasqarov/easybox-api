from pydantic import BaseModel, Field
from typing import List

class CartAddBoxRequest(BaseModel):
    box_id: str
    selected_product_ids: List[str]
    qty: int = Field(default=1, ge=1, le=999)

class CartUpdateQtyRequest(BaseModel):
    qty: int = Field(ge=1, le=999)

class CartProductLine(BaseModel):
    id: str
    title: str
    price: int

class CartBoxLine(BaseModel):
    id: int
    box_id: str
    title: str
    qty: int
    selected_products: List[CartProductLine]
    line_total: int

class CartResponse(BaseModel):
    items_count: int
    subtotal: int
    total: int
    boxes: List[CartBoxLine]