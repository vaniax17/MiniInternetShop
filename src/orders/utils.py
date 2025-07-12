from fastapi import Request, HTTPException

from src.cache.shopping_cart.cache_service import cache_all_products_for_order_get
from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.products.models import Product
from src.shopping_cart.models import ShoppingCart
from src.shopping_cart.utils import get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true

from sqlalchemy import select, update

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

async def get_from_shopping_cart_quantity_by_uuid_of_product(request: Request, uuid: str):
    try:
        username = await decode_jwt_token(request)
        cached = await cache_all_products_for_order_get(username)
        if cached is not None:
            for product in cached["all_products_for_order"]:
                if product["uuid"] == uuid:
                    return product["quantity"]

        async with get_session() as session:
            stmt = await session.execute(
                select(ShoppingCart).where(
                    ShoppingCart.owner_username == username,
                    ShoppingCart.product == uuid
                )
            )

            result = stmt.scalars().first()
            return result.quantity
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def check_correct_shopping_cart(request: Request):
    try:
        username = await decode_jwt_token(request)
        async with get_session() as session:
            for add_to_order in await get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true(
                    request=request
            ):
                stmt = await session.execute(
                    select(Product).where(Product.uuid == add_to_order)
                )
                result = stmt.scalar_one_or_none()
                stmt_for_quantity = await session.execute(

                    select(ShoppingCart)
                    .where(ShoppingCart.owner_username == username)
                )
                result_for_quantity = stmt_for_quantity.scalar_one_or_none()

                if result.quantity > result_for_quantity.quantity and result_for_quantity.add_to_order == True:
                    await session.execute(
                        update(ShoppingCart).where(ShoppingCart.product == add_to_order).values(add_to_order=False)
                    )
                    return True
            return False
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
