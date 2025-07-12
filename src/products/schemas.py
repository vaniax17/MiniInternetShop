from uuid import UUID

from pydantic import BaseModel

from src.products.enum import ProductsCategories


class ProductBase(BaseModel):
    tittle: str
    description: str

class ProductAdd(ProductBase):
    category: ProductsCategories
    price: float
    quantity: int = 0

class ProductOutAdd(ProductAdd):
    owner: str

class ProductGetByUUID(BaseModel):
    uuid: UUID

class ProductOutGet(ProductGetByUUID, ProductOutAdd):
    pass

class ProductsUUIDGetBySellerName(BaseModel):
    name: str

class ProductsGetAllDataBySellerName(ProductsUUIDGetBySellerName):
    pass

class OutGetAllProductsUUIDs(BaseModel):
    products_uuids: list[UUID]

class OutGetAllProductsData(BaseModel):
    products: list[ProductOutGet]

class ProductRemove(BaseModel):
    uuid: UUID

class GetPriceByUUID(BaseModel):
    uuid: UUID