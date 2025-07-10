import json
from uuid import UUID

from src.cache.redis import get_redis

async def cache_get(key: str):
    redis = await get_redis()
    return await redis.get(key)

async def cache_set(key: str, value: str, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(key, value, ex=expire)

async def cache_user_set(key: str, value: dict, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(f"user: {key}", json.dumps(value), ex=expire)

async def cache_exists(where: str, key: str) -> bool:
    redis = await get_redis()
    return await redis.exists(f"{where}: {key}")

async def cache_user_get(key: str):
    redis = await get_redis()
    if await cache_exists("user", key):
        value = await redis.get(f"user: {key}")
        if value:
            return json.loads(value)
        else:
            return True
    return None