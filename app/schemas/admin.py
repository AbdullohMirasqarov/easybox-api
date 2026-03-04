from pydantic import BaseModel, Field
from typing import List, Optional

# -------- Products --------
class ProductCreate(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    title: str = Field(..., min_length=1, max_length=200)
    price: int = Field(..., ge=0)
    image: str = ""

class ProductUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    price: Optional[int] = Field(default=None, ge=0)
    image: Optional[str] = None

class ProductOut(BaseModel):
    id: str
    title: str
    price: int
    image: str

# -------- Boxes --------
class BoxCreate(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    occasion_tags: List[str] = []
    image: str = ""
    min_selected: int = Field(default=1, ge=1)
    max_selected: Optional[int] = Field(default=None, ge=1)

class BoxUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    occasion_tags: Optional[List[str]] = None
    image: Optional[str] = None
    min_selected: Optional[int] = Field(default=None, ge=1)
    max_selected: Optional[int] = Field(default=None, ge=1)

class BoxOut(BaseModel):
    id: str
    title: str
    description: str
    occasion_tags: List[str]
    image: str
    min_selected: int
    max_selected: Optional[int] = None

# Box tarkibi mapping
class BoxProductsPut(BaseModel):
    items: List[dict]  # tez MVP; pastda tozalaymiz

class BoxProductMapItem(BaseModel):
    product_id: str
    default_selected: bool = True

class BoxProductsPut2(BaseModel):
    items: List[BoxProductMapItem]