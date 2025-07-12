import json

from src.cache.cache_service import cache_exists
from src.cache.redis import get_redis


async def cache_order_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"order: {key}", json.dumps(value), ex=expire)

async def cache_order_get(key: str):
    redis = await get_redis()
    value = await redis.get(f"order: {key}")
    if await cache_exists("order", key):
        if value:
            return json.loads(value)
        else:
            return True
    return None