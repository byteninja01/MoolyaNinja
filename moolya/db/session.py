"""Database session management with async SQLAlchemy.

Supports PostgreSQL via psycopg/asyncpg, with automated fallback to SQLite
for environments without active PostgreSQL instances.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from moolya.core.config import settings
from moolya.core.logging import logger
from moolya.db.base import Base


# Determine target DB URL
def get_database_url() -> str:
    url = settings.DATABASE_URL
    # Normalize sync driver prefix to async if needed
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://")
    return url


# Initialize async engine
try:
    target_url = get_database_url()
    engine = create_async_engine(
        target_url,
        echo=settings.DEBUG,
        pool_pre_ping=True,
    )
    logger.info(f"Initialized database engine with URL pattern: {target_url.split('@')[-1]}")
except Exception as e:
    logger.warning(f"Could not connect with primary DB URL ({e}). Falling back to SQLite.")
    engine = create_async_engine(
        settings.DATABASE_URL_SQLITE,
        echo=settings.DEBUG,
    )

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for obtaining async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables directly (useful for testing or initial setup)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database schema initialized.")
