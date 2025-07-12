from uuid import UUID

from fastapi import APIRouter, Request, HTTPException

from src.products.crud import add_product_to_shop, get_product_by_uuid, get_products_uuids_by_seller_name, \
    get_products_all_data_by_seller_name, get_all_products_uuids, get_all_products_data, remove_product_from_shop
from src.products.enum import ProductsCategories
from src.products.schemas import ProductAdd, ProductGetByUUID, ProductsUUIDGetBySellerName, \
    ProductsGetAllDataBySellerName, ProductRemove

router = APIRouter()


@router.post("/add_product")
async def add_product_endpoint(
        tittle: str,
        description: str,
        price: float,
        category: ProductsCategories,
        request: Request,
        quantity: int = 0,
):
    try:
        product_data = ProductAdd(
            tittle=tittle,
            description=description,
            price=price,
            category=category,
            quantity=quantity,
        )
        return await add_product_to_shop(product_data, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/product/{uuid}")
async def get_product_endpoint(uuid: UUID):
    try:
        product_data = ProductGetByUUID(uuid=uuid)
        return await get_product_by_uuid(product_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/uuids/by/{seller}")
async def get_products_uuids_by_seller_name_endpoint(seller: str):
    try:
        owner_data = ProductsUUIDGetBySellerName(name=seller)
        return await get_products_uuids_by_seller_name(owner_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/all/by/{seller}")
async def get_products_all_data_by_seller_name_endpoint(seller: str):
    try:
        owner_data = ProductsGetAllDataBySellerName(name=seller)
        return await get_products_all_data_by_seller_name(owner_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/uuids/all")
async def get_all_products_uuids_endpoint():
    try:
        return await get_all_products_uuids()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/with_data/all")
async def get_all_products_with_data_endpoint():
    try:
        return await get_all_products_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/product/delete/{uuid}")
async def delete_product_endpoint(uuid: UUID, request: Request):
    try:
        product_data = ProductRemove(uuid=uuid)
        return await remove_product_from_shop(product_data, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))