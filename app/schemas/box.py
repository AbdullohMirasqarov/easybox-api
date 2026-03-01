from pydantic import BaseModel
from typing import List

class BoxListItem(BaseModel):
    id: str
    title: str
    occasion_tags: List[str]
    image: str
    starting_price: int

class BoxListResponse(BaseModel):
    items: List[BoxListItem]
    total: int

class BoxProductItem(BaseModel):
    id: str
    title: str
    price: int
    image: str
    default_selected: bool = True

class BoxDetailResponse(BaseModel):
    id: str
    title: str
    description: str
    occasion_tags: List[str]
    images: List[str]
    min_selected: int
    products: List[BoxProductItem]