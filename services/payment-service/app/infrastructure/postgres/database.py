import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.infrastructure.postgres.models import Base

database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://payment_user:payment_password@localhost:5435/payment_db",
)
async_database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(async_database_url)
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def create_database_schema() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        await connection.execute(
            text(
                "ALTER TABLE payment_inbox_messages "
                "ADD COLUMN IF NOT EXISTS event_id VARCHAR"
            )
        )
        await connection.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS "
                "payment_inbox_messages_event_id_key "
                "ON payment_inbox_messages (event_id) "
                "WHERE event_id IS NOT NULL"
            )
        )


async def dispose_engine() -> None:
    await engine.dispose()
