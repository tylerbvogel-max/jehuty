from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

engine = create_async_engine(
    settings.database_url,
    echo=False,
    connect_args={"timeout": 30},  # SQLite busy timeout: wait up to 30s for locks
)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        yield session


async def init_db():
    """Create tables if they don't exist (first run only).

    Schema migrations are managed by Alembic. Run:
        alembic upgrade head
    to apply pending migrations.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
