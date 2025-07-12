from uuid import UUID

from pydantic import BaseModel

class ShoppingCartAdd(BaseModel):
    product_uuid: UUID
    quantity: int = 1

class ShoppingCartOutAdd(BaseModel):
    product_uuid: UUID
    product_tittle: str
    product_description: str
    product_price: float
    product_category: str
    product_owner: str
    quantity: int
    total_price: float
    add_to_order: bool

class RemoveProductFromCart(BaseModel):
    uuid: UUID

class SetStatusForAddToOrder(BaseModel):
    product_uuid: UUID
    add_to_order: bool

class GetShoppingCartAllPriceByUsernameOut(BaseModel):
    all_products_price: float

class GetShoppingCartOneProductPriceByUUID(BaseModel):
    uuid: UUID

class GetShoppingCartOneProductPriceByUUIDOut(BaseModel):
    product_price: float