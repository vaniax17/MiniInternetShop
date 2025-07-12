from fastapi import Request, HTTPException

from src.cache.shopping_cart.cache_service import cache_all_products_for_order_get
from src.core.jwt import decode_jwt_token
from src.shopping_cart.utils import get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true


async def get_products_from_shopping_cart_by_username_for_add_to_order(request: Request):
    try:
        username = await decode_jwt_token(request)
        cached = await cache_all_products_for_order_get(username)
        if cached is not None:
            return cached["all_products_for_order"]

        products_to_order = await get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true(request)
        return products_to_order
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))