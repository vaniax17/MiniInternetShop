from uuid import UUID

from fastapi import APIRouter, Request, HTTPException

from src.orders.crud import create_order, get_orders_user, change_status_of_order, get_products_from_order
from src.orders.enum import OrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/create")
async def create_order_endpoint(request: Request):
    try:
        return await create_order(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my_orders")
async def get_my_orders_endpoint(request: Request):
    try:
        return await get_orders_user(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/change_status/{uuid}")
async def change_status_of_order_endpoint(uuid: UUID, status: OrderStatus,request: Request):
    try:
        return await change_status_of_order(uuid, status, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get_products_from_order/{uuid}")
async def get_products_from_order_endpoint(uuid: UUID, request: Request):
    try:
        return await get_products_from_order(uuid, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))