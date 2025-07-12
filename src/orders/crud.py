from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.orders.models import Order
from src.orders.schemas import OrderCreate

from fastapi import Request

from src.orders.utils import gen_uuid


async def create_order(order: OrderCreate, request: Request):
    try:
        async with get_session() as session:
            username = await decode_jwt_token(request)

            uuid_for_order = gen_uuid()

            order_db = Order(owner_username=username, uuid=uuid_for_order, products=)