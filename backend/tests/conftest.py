"""Shared fixtures for the Jehuty test suite.

Provides an in-memory async SQLite database so tests never touch the
production DB. Each test function gets a fresh session with all tables
created from the ORM models.
"""
import asyncio
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database import Base
import app.models  # noqa: F401 — ensure all models are registered on Base


# ---------------------------------------------------------------------------
# Event-loop fixture (session-scoped so the engine can be reused)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def event_loop():
    """Override the default event loop to be session-scoped."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ---------------------------------------------------------------------------
# Database engine & session (function-scoped for isolation)
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture
async def engine():
    """Create a fresh in-memory SQLite engine per test."""
    eng = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def db(engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide an async session bound to the in-memory engine."""
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
