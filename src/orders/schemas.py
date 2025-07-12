from pydantic import BaseModel

class OrderBase(BaseModel):
    address: str
    total_price: float

class OrderCreate(OrderBase):
    pass