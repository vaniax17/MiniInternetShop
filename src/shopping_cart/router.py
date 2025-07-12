from uuid import UUID

from fastapi import APIRouter, Request, HTTPException

from src.shopping_cart.crud import add_to_cart, get_shopping_cart, get_shopping_cart_with_all_data, \
    remove_one_quantity_from_cart, set_status_for_add_to_order
from src.shopping_cart.schemas import ShoppingCartAdd, RemoveProductFromCart, SetStatusForAddToOrder

router = APIRouter(prefix="/shopping_cart", tags=["Shopping Cart"])

@router.post("/add/{uuid}")
async def add_to_cart_endpoint(uuid: UUID, quantity: int, request: Request):
    try:
        cart_data = ShoppingCartAdd(product_uuid=uuid, quantity=quantity)
        return await add_to_cart(cart_data, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cart")
async def get_cart_endpoint(request: Request):
    try:
        return await get_shopping_cart(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/all/cart")
async def get_cart_with_all_data_endpoint(request: Request):
    try:
        return await get_shopping_cart_with_all_data(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/remove_one_quantity/{uuid}")
async def remove_one_quantity_endpoint(uuid: UUID, request: Request):
    try:
        cart_data = RemoveProductFromCart(uuid=uuid)
        return await remove_one_quantity_from_cart(cart_data, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/remove/{uuid}")
async def remove_product_endpoint(uuid: UUID, request: Request):
    try:
        cart_data = RemoveProductFromCart(uuid=uuid)
        return await remove_one_quantity_from_cart(cart_data, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/set_status_for_add_to_order/{uuid}")
async def set_status_for_add_to_order_endpoint(uuid: UUID, is_add: bool,request: Request):
    try:
        order = SetStatusForAddToOrder(product_uuid=uuid, add_to_order=is_add)
        return await set_status_for_add_to_order(order, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))