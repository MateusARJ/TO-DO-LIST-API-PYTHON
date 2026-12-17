"""Engine única por aplicação e uma sessão por requisição."""

from functools import lru_cache

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    create_async_engine,
)

from todo_api.config import Settings


@lru_cache
def get_engine() -> AsyncEngine:
    return create_async_engine(Settings().DATABASE_URL, pool_pre_ping=True)


async def get_session():
    async with AsyncSession(get_engine(), expire_on_commit=False) as session:
        yield session
