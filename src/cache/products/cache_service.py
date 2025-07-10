import json

from src.cache.cache_service import cache_exists
from src.cache.redis import get_redis


async def cache_product_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"product: {key}", json.dumps(value), ex=expire)

async def cache_product_get(key: str):
    redis = await get_redis()
    if await cache_exists("product", key):
        value = await redis.get(f"product: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def cache_seller_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"seller: {key}", json.dumps(value), ex=expire)

async def cache_seller_get(key: str):
    redis = await get_redis()
    if await cache_exists("seller", key):
        value = await redis.get(f"seller: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def cache_all_products_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"all_products: {key}", json.dumps(value), ex=expire)

async def cache_all_products_get(key: str):
    redis = await get_redis()
    if await cache_exists("all_products", key):
        value = await redis.get(f"all_products: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def cache_price_by_uuid_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"price_by_uuid: {key}", json.dumps(value), ex=expire)

async def cache_price_by_uuid_get(key: str):
    redis = await get_redis()
    if await cache_exists("price_by_uuid", key):
        value = await redis.get(f"price_by_uuid: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def clear_all_products_cache():
    redis = await get_redis()
    await redis.delete("all_products:*")

async def clear_only_one_seller_cache(key: str):
    redis = await get_redis()
    await redis.delete(f"seller: {key}")

