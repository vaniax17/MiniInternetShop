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

async def cache_all_products_price_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"all_products_price: {key}", json.dumps(value), ex=expire)

async def cache_all_products_price_get(key: str):
    redis = await get_redis()
    if await cache_exists("all_products_price", key):
        value = await redis.get(f"all_products_price: {key}")
        if value:
            data = json.loads(value)
            return data
        else:
            return True
    return None

async def clear_only_one_shopping_cart_cache(key: str):
    redis = await get_redis()
    await redis.delete(f"shopping_cart: {key}")
    await redis.delete(f"shopping_cart_with_all_data: {key}")

async def clear_only_one_all_products_price_cache(key: str):
    redis = await get_redis()
    await redis.delete(f"all_products_price: {key}")
    await redis.delete(f"product_price_by_uuid: {key}")

async def cache_product_price_by_uuid_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"product_price_by_uuid: {key}", json.dumps(value), ex=expire)

async def cache_product_price_by_uuid_get(key: str):
    redis = await get_redis()
    if await cache_exists("product_price_by_uuid", key):
        value = await redis.get(f"product_price_by_uuid: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def cache_all_products_for_order_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"all_products_for_order: {key}", json.dumps(value), ex=expire)

async def cache_all_products_for_order_get(key: str):
    redis = await get_redis()
    if await cache_exists("all_products_for_order", key):
        value = await redis.get(f"all_products_for_order: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None

async def clear_all_products_for_order_cache(key: str):
    redis = await get_redis()
    await redis.delete(f"all_products_for_order: {key}")