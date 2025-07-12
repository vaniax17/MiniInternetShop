from uuid import UUID

from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.orders.models import Order

from fastapi import Request, HTTPException

from src.orders.utils import get_products_from_shopping_cart_by_username_for_add_to_order
from src.core.utils import gen_uuid
from src.shopping_cart.models import ShoppingCart

from sqlalchemy import select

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

            session.add(order_db)

            for delete_product in all_products_for_order:
                stmt = await session.execute(
                    select(ShoppingCart).where(
                        ShoppingCart.owner_username == username,
                        ShoppingCart.product == delete_product,
                    )
                )
                result = stmt.scalars().first()
                await session.delete(result)

            return {"uuid": uuid_for_order}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))