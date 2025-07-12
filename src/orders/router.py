from fastapi import APIRouter, Request, HTTPException

from src.orders.crud import create_order

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/create")
async def create_order_endpoint(request: Request):
    try:
        return await create_order(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))