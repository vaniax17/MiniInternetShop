from src.cache.shopping_cart.cache_service import cache_shopping_cart_get, cache_shopping_cart_set, \
    clear_shopping_cart_cache_only_for_one, cache_shopping_cart_with_all_data_set, \
    cache_shopping_cart_with_all_data_get, clear_all_products_for_order_cache, cache_all_products_for_order_set
from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.products.crud import get_product_by_uuid, get_price_by_uuid
from src.products.schemas import ProductGetByUUID, GetPriceByUUID
from src.shopping_cart.models import ShoppingCart
from src.shopping_cart.schemas import ShoppingCartAdd, ShoppingCartOutAdd, RemoveProductFromCart, \
    SetStatusForAddToOrder, GetShoppingCartOneProductPriceByUUID

from fastapi import Request, HTTPException

from sqlalchemy import select, update

from src.shopping_cart.utils import get_shopping_cart_one_product_price_by_uuid, \
    get_shopping_cart_all_price_by_username, get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true, \
    check_correct_shopping_cart


async def add_to_cart(cart: ShoppingCartAdd, request: Request):
    try:
        async with get_session() as session:
            username = await decode_jwt_token(request)
            if username is None:
                raise Exception("Invalid token")

            product_data_by_uuid = ProductGetByUUID(uuid=cart.product_uuid)
            product_uuid_str = str(cart.product_uuid)
            product_data = await get_product_by_uuid(product_data_by_uuid)

            if product_data is None or product_uuid_str is None or product_data_by_uuid is None:
                raise Exception("Product not found")

            if not product_data.quantity > cart.quantity and cart.quantity != product_data.quantity:
                raise Exception(f"Quantity is too high maximum for this is {product_data.quantity}")

            await check_correct_shopping_cart(request)

            stmt = await session.execute(
                select(ShoppingCart)
                .where(
                    ShoppingCart.owner_username == username,
                    ShoppingCart.product == cart.product_uuid,
                )
            )
            result = stmt.scalar_one_or_none()

            if not result:
                cart_db = ShoppingCart(
                    owner_username=username,
                    product=cart.product_uuid,
                    quantity=cart.quantity,
                )

                session.add(cart_db)

                await clear_shopping_cart_cache_only_for_one(username)
                return {"success": True}

            if result.quantity >= product_data.quantity:
                raise Exception("Quantity is too high")

            stmt_for_quantity = await session.execute(
                select(ShoppingCart)
                .where(ShoppingCart.product == cart.product_uuid,
                       ShoppingCart.owner_username == username
                )
            )
            result_for_quantity = stmt_for_quantity.scalar_one_or_none()

            new_quantity = cart.quantity + result_for_quantity.quantity
            await session.execute(
                update(ShoppingCart)
                .where(ShoppingCart.product == product_uuid_str)
                .values(quantity=new_quantity)
            )

            shopping_cart_data = []

            total_price = 0
            stmt_for_items = await session.execute(
                select(ShoppingCart)
                .where(ShoppingCart.owner_username == username)
            )

            result_for_items = stmt_for_items.scalars().all()

            for product in result_for_items:
                if product.quantity == 1:
                    price = await get_price_by_uuid(GetPriceByUUID(uuid=product.product))
                    total_price += price
                elif product.quantity > 1:
                    price = await get_price_by_uuid(GetPriceByUUID(uuid=product.product))
                    total_price += price * product.quantity

                total_product_price = await get_shopping_cart_one_product_price_by_uuid(
                    product=GetShoppingCartOneProductPriceByUUID(uuid=cart.product_uuid),
                )

                shopping_cart_data.append({
                    "product": str(product.product),
                    "quantity": product.quantity,
                    "total_product_price": total_product_price,
                    "add_to_order": product.add_to_order,
                })

            cache_data = {"shopping_cart": shopping_cart_data, "total_price": total_price}

            await clear_shopping_cart_cache_only_for_one(username)
            await cache_shopping_cart_set(username, cache_data)

            return ShoppingCartOutAdd(
                product_uuid=product_data.uuid,
                product_tittle=product_data.tittle,
                product_description=product_data.description,
                product_price=product_data.price,
                product_category=product_data.category,
                product_owner=product_data.owner,
                quantity=cart.quantity,
                total_price=total_price,
                add_to_order=product.add_to_order,
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_shopping_cart(request: Request):
    try:
        username = await decode_jwt_token(request)
        if username is None:
            raise Exception("Invalid token")

        cached = await cache_shopping_cart_get(username)
        if cached is not None:
            return [cached["shopping_cart"], cached["total_price"]]

        async with get_session() as session:
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.owner_username == username))
            result = stmt.scalars().all()

            if result is None:
                raise HTTPException(status_code=404, detail="Shopping cart not found")

            shopping_cart_data = []

            await check_correct_shopping_cart(request)

            total_price = 0
            for product in result:
                if product.quantity == 1:
                    price = await get_price_by_uuid(GetPriceByUUID(uuid=product.product))
                    total_price += price
                elif product.quantity > 1:
                    total_price += await get_price_by_uuid(GetPriceByUUID(uuid=product.product)) * product.quantity

                    shopping_cart_data.append({
                        "product": str(product.product),
                        "quantity": product.quantity,
                        "add_to_order": product.add_to_order,
                    })

            cache_data = {"shopping_cart": shopping_cart_data, "total_price": total_price}

            await cache_shopping_cart_set(username, cache_data)

            return shopping_cart_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_shopping_cart_with_all_data(request: Request):
    try:
        username = await decode_jwt_token(request)
        if username is None:
            raise Exception("Invalid token")

        cached = await cache_shopping_cart_with_all_data_get(username)
        if cached is not None:
            return cached["shopping_cart_with_all_data"]

        async with get_session() as session:
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.owner_username == username))
            result = stmt.scalars().all()

            all_data_of_cart = []

            all_data_of_cart_for_cache = []

            await check_correct_shopping_cart(request)

            for product in result:
                product_data = ProductGetByUUID(uuid=product.product)
                data = await get_product_by_uuid(product_data)
                all_data_of_cart.append({
                    **data.model_dump(),
                    "add_to_order": product.add_to_order,
                    "quantity": product.quantity,
                    "total_product_price": await get_shopping_cart_one_product_price_by_uuid(
                        product=GetShoppingCartOneProductPriceByUUID(uuid=product.product)
                    )
                })
                all_data_of_cart_for_cache.append({
                    **data.model_dump(),
                    "uuid": str(data.uuid),
                    "category": data.category.value,
                    "quantity": product.quantity,
                    "add_to_order": product.add_to_order,
                    "total_product_price": await get_shopping_cart_one_product_price_by_uuid(
                        product=GetShoppingCartOneProductPriceByUUID(uuid=product.product)
                    )
                })
            all_data_of_cart_for_cache.append(dict(await get_shopping_cart_all_price_by_username(request=request)))
            all_data_of_cart.append(await get_shopping_cart_all_price_by_username(request=request))

            cache_data = {"shopping_cart_with_all_data": all_data_of_cart_for_cache}

            cache_data_for_order = {
                "all_products_for_order":
                    str(await get_all_products_uuids_from_shopping_cart_where_add_to_order_is_true(request=request))
            }

            await cache_shopping_cart_with_all_data_set(username, cache_data)
            await cache_all_products_for_order_set(username, cache_data_for_order)

            return all_data_of_cart
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def remove_one_quantity_from_cart(product_uuid: RemoveProductFromCart, request: Request):
    try:
        async with get_session() as session:
            username = await decode_jwt_token(request)
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.owner_username == username))
            result = stmt.scalars().all()

            if result is None:
                raise HTTPException(status_code=404, detail="Shopping cart not found")

            await check_correct_shopping_cart(request)

            for product in result:
                if product.product == product_uuid.uuid:
                    new_quantity = product.quantity - 1
                    if new_quantity == 0:
                        product_to_delete = ShoppingCart(product=product_uuid.uuid)
                        await session.delete(product_to_delete)
                        await clear_shopping_cart_cache_only_for_one(username)
                        await clear_all_products_for_order_cache(username)
                        return {"success": True}
                    else:
                        await session.execute(
                            update(ShoppingCart)
                            .where(ShoppingCart.product == product_uuid.uuid)
                            .values(quantity=new_quantity)
                        )
                        await clear_shopping_cart_cache_only_for_one(username)
                        await clear_all_products_for_order_cache(username)
                        return {"success": True}
            return {"success": False}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def remove_product_from_cart(product_uuid: RemoveProductFromCart, request: Request):
    try:
        async with get_session() as session:
            username = await decode_jwt_token(request)
            stmt = await session.execute(select(ShoppingCart).where(ShoppingCart.owner_username == username))
            result = stmt.scalars().all()

            if result is None:
                raise Exception("Shopping cart not found")

            await check_correct_shopping_cart(request)

            product_to_delete = ShoppingCart(product=product_uuid.uuid)
            await session.delete(product_to_delete)
            await clear_shopping_cart_cache_only_for_one(username)
            return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def set_status_for_add_to_order(order: SetStatusForAddToOrder, request: Request):
    try:
        username = await decode_jwt_token(request)
        if username is None:
            raise Exception("Invalid token")

        async with get_session() as session:
            stmt = await session.execute(
                select(ShoppingCart)
                .where(ShoppingCart.owner_username == username)
            )
            result = stmt.scalars().all()

            if result is None:
                raise Exception("Shopping cart not found")

            await check_correct_shopping_cart(request)

            await session.execute(
                update(ShoppingCart)
                .where(ShoppingCart.product == order.product_uuid)
                .values(add_to_order=order.add_to_order)
            )

            return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
