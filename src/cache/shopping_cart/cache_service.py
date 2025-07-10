import json
from src.cache.cache_service import cache_exists
from src.cache.redis import get_redis

async def cache_shopping_cart_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"shopping_cart: {key}", json.dumps(value), ex=expire)

async def cache_shopping_cart_get(key: str):
    redis = await get_redis()
    if await cache_exists("shopping_cart", key):
        value = await redis.get(f"shopping_cart: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def clear_shopping_cart_cache_only_for_one(key: str):
    redis = await get_redis()
    await redis.delete(f"shopping_cart: {key}")

async def cache_shopping_cart_with_all_data_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"shopping_cart_with_all_data: {key}", json.dumps(value), ex=expire)

async def cache_shopping_cart_with_all_data_get(key: str):
    redis = await get_redis()
    if await cache_exists("shopping_cart_with_all_data", key):
        value = await redis.get(f"shopping_cart_with_all_data: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None