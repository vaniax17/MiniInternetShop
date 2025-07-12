from fastapi import Request, HTTPException

from src.cache.shopping_cart.cache_service import cache_all_products_price_get, cache_all_products_price_set, \
    cache_product_price_by_uuid_get, cache_product_price_by_uuid_set
from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.products.crud import get_price_by_uuid
from src.products.models import Product
from src.products.schemas import GetPriceByUUID
from src.shopping_cart.models import ShoppingCart

from sqlalchemy import select, func

from src.shopping_cart.schemas import GetShoppingCartAllPriceByUsernameOut, GetShoppingCartOneProductPriceByUUID

async def get_shopping_cart_all_price_by_username(request: Request):
    try:
        username = await decode_jwt_token(request)
        cached = await cache_all_products_price_get(username)
        if cached is not None:
            return GetShoppingCartAllPriceByUsernameOut(
                all_products_price=cached["all_products_price"]
            )

        async with get_session() as session:
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.owner_username == username))
            result = stmt.scalars().all()

            all_products_price = 0
            for product in result:
                product_price = await get_price_by_uuid(GetPriceByUUID(uuid=product.product))
                if product.quantity > 1:
                    all_products_price += product_price * product.quantity
                else:
                    all_products_price += product_price

            cache_data = {"all_products_price": all_products_price}

            await cache_all_products_price_set(username, cache_data)

            return GetShoppingCartAllPriceByUsernameOut(
                all_products_price=all_products_price
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_shopping_cart_one_product_price_by_uuid(
        product: GetShoppingCartOneProductPriceByUUID,
):
    try:
        cached = await cache_product_price_by_uuid_get(str(product.uuid))
        if cached is not None:
            return cached["product_price_by_uuid"]

        async with get_session() as session:
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.product == product.uuid))
            result = stmt.scalars().first()

            product_price_by_uuid = 0
            if result is not None:
                if result.quantity == 1:
                    product_price = await get_price_by_uuid(GetPriceByUUID(uuid=result.product))
                    product_price_by_uuid = product_price
                elif result.quantity > 1:
                    product_price = await get_price_by_uuid(GetPriceByUUID(uuid=result.product))
                    product_price_by_uuid = product_price * result.quantity

            cache_data = {"product_price_by_uuid": product_price_by_uuid}

            await cache_product_price_by_uuid_set(str(product.uuid), cache_data)

            return product_price_by_uuid
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true(request: Request):
    try:
        username = await decode_jwt_token(request)
        async with get_session() as session:
            stmt = await session.execute(
                select(ShoppingCart.product).where(
                    ShoppingCart.owner_username == username,
                    ShoppingCart.add_to_order == True,
                )
            )
            result = stmt.scalars().all()

            return result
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

                if result.quantity < result_for_quantity.quantity:
                    await session.execute(
                        update(ShoppingCart).where(ShoppingCart.product == add_to_order).values(add_to_order=False)
                    )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
