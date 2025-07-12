from uuid import uuid4

from fastapi import Request, HTTPException

from src.cache.shopping_cart.cache_service import cache_shopping_cart_get
from src.core.jwt import decode_jwt_token
from src.db.database import get_session


def gen_uuid():
    return uuid4()

async def get_products_from_shopping_cart_by_username_for_add_to_order(request: Request):
    try:
        username = await decode_jwt_token(request)
        cached = await cache_shopping_cart_get(username)
        if cached is not None:
            return cached["shopping_cart"]



        async with get_session() as session:
            pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))