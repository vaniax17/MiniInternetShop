from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from src.core.config import settings

URL = f"{settings.db_url}{settings.db_name}"

engine = create_async_engine(URL, echo=settings.db_debug)

create_async_session = async_sessionmaker(engine, expire_on_commit=False)

@asynccontextmanager
async def get_session():
    async with create_async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
