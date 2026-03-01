from pydantic import BaseModel, Field

class CreateOrderRequest(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=200)
    phone: str = Field(min_length=5, max_length=50)
    delivery_type: str = Field(min_length=2, max_length=50)
    payment_method: str = Field(min_length=2, max_length=50)
    comment: str = Field(default="", max_length=500)

class CreateOrderResponse(BaseModel):
    order_id: int
    status: str
    total: int