from redis.asyncio import Redis, from_url

from src.core.config import settings

redis: Redis | None = None

async def init_redis() -> None:
    global redis
    if redis is None:
        redis = await from_url(settings.cache_url, encoding="utf-8", decode_responses=True)

async def get_redis() -> Redis:
    global redis
    if redis is None:
        await init_redis()
    return redis