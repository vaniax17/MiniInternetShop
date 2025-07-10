from src.cache.redis import get_redis

async def cache_get(key: str):
    redis = await get_redis()
    return await redis.get(key)

async def cache_set(key: str, value: str, expire: int = 60*5):
    redis = await get_redis()
    await redis.set(key, value, ex=expire)

async def cache_exists(where: str, key: str) -> bool:
    redis = await get_redis()
    return await redis.exists(f"{where}: {key}")
