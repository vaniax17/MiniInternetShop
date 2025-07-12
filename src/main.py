from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from src.cache.redis import init_redis
from src.db.init import init_db
from src.user.router import router as user_router
from src.products.router import router as product_router
from src.shopping_cart.router import router as shopping_cart_router
from src.orders.router import router as orders_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    yield
app = FastAPI(lifespan=lifespan)

app.include_router(user_router)
app.include_router(product_router)
app.include_router(shopping_cart_router)
app.include_router(orders_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)