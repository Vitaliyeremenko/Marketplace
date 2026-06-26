from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.payment_service import PaymentService
from app.infrastructure.postgres.database import async_session_factory
from app.infrastructure.postgres.payment_repository import PostgresPaymentRepository


async def get_payment_service() -> AsyncGenerator[PaymentService, None]:
    async with async_session_factory() as session:
        repository = PostgresPaymentRepository(session=session)
        yield PaymentService(repository=repository)
