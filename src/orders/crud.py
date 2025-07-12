from uuid import UUID

from src.cache.orders.cache_service import cache_order_set, cache_order_get
from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.orders.enum import OrderStatus
from src.orders.models import Order

from fastapi import Request, HTTPException

from src.orders.utils import get_products_from_shopping_cart_by_username_for_add_to_order, \
    get_from_shopping_cart_quantity_by_uuid_of_product, check_correct_shopping_cart
from src.core.utils import gen_uuid
from src.products.models import Product
from src.shopping_cart.models import ShoppingCart

from sqlalchemy import select, update, func

from src.user.models import User


async def create_order(request: Request):
    try:
        async with get_session() as session:
            username = await decode_jwt_token(request)

            uuid_for_order = gen_uuid()

            all_products_for_order = await get_products_from_shopping_cart_by_username_for_add_to_order(request)

            if len(all_products_for_order) == 0:
                raise Exception("No products in shopping cart")

            products = [str(p) for p in all_products_for_order]

            order_db = Order(owner_username=username, uuid=uuid_for_order, products=products)

            if not await check_correct_shopping_cart(request):
                raise HTTPException(status_code=400, detail="Incorrect quantity of products in shopping cart")

            session.add(order_db)

            for delete_product in all_products_for_order:
                quantity_of_product = await get_from_shopping_cart_quantity_by_uuid_of_product(
                    request, str(delete_product)
                )
                stmt = await session.execute(
                    select(ShoppingCart).where(
                        ShoppingCart.owner_username == username,
                        ShoppingCart.product == str(delete_product),
                    )
                )

                await session.execute(
                    update(Product).where(Product.uuid == delete_product)
                    .values(quantity=Product.quantity - quantity_of_product)
                )

                result = stmt.scalars().first()
                await session.delete(result)

            await session.execute(
                update(User).where(User.username == username)
                .values(orders_uuids=func.array_append(User.orders_uuids, str(uuid_for_order)))
            )

            cache_data = {"products": products}

            await cache_order_set(str(uuid_for_order), cache_data)

            return {"uuid": uuid_for_order}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_products_from_order(uuid: UUID, request: Request):
    try:
        username = await decode_jwt_token(request)
        cached = await cache_order_get(str(uuid))
        if cached is not None:
            return cached["products"]

        async with get_session() as session:
            stmt = await session.execute(
                select(Order).where(Order.uuid == uuid)
            )
            result = stmt.scalars().first()
            if result is None:
                raise HTTPException(status_code=404, detail="Order not found")

            if result.owner_username != username:
                raise HTTPException(status_code=403, detail="You don't have permission to view this order")
            return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_orders_user(request: Request):
    try:
        username = await decode_jwt_token(request)
        async with get_session() as session:
            stmt = await session.execute(
                select(Order).where(Order.owner_username == username)
            )
            result = stmt.scalars().all()

            return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def change_status_of_order(uuid: UUID, status: OrderStatus, request: Request):
    try:
        seller = await decode_jwt_token(request)
        async with get_session() as session:
            stmt = await session.execute(
                select(Order).where(Order.uuid == uuid)
            )
            result = stmt.scalars().first()

            if result.owner_username != seller:
                raise HTTPException(status_code=403, detail="You don't have permission to change this order status")

            if result.status == OrderStatus.PENDING:
                result.status = status
                return {"message": "Order status changed successfully"}
            else:
                raise HTTPException(status_code=400, detail="Order status can't be changed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
