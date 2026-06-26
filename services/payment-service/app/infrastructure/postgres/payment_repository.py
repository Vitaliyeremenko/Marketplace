from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.payment import Payment, PaymentStatus
from app.infrastructure.postgres.models import (
    PaymentInboxMessageModel,
    PaymentModel,
    PaymentOutboxMessageModel,
)


@dataclass
class OutboxMessage:
    id: str
    aggregate_id: str
    type: str
    routing_key: str
    payload: dict
    status: str
    attempts: int
    last_error: str | None
    created_at: datetime
    published_at: datetime | None


class PostgresPaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, payment: Payment) -> None:
        self.session.add(
            PaymentModel(
                id=payment.id,
                order_id=payment.order_id,
                user_id=payment.user_id,
                status=payment.status,
                amount=payment.amount,
                currency=payment.currency,
                processed_at=payment.processed_at,
            )
        )
        await self.session.commit()

    async def save_with_outbox(
        self,
        payment: Payment,
        routing_key: str,
        payload: dict,
    ) -> None:
        self.session.add(
            PaymentModel(
                id=payment.id,
                order_id=payment.order_id,
                user_id=payment.user_id,
                status=payment.status,
                amount=payment.amount,
                currency=payment.currency,
                processed_at=payment.processed_at,
            )
        )
        self.session.add(
            PaymentOutboxMessageModel(
                id=str(uuid4()),
                aggregate_id=payment.id,
                type="PaymentResult",
                routing_key=routing_key,
                payload=payload,
                status="PENDING",
                attempts=0,
                created_at=datetime.now(timezone.utc),
            )
        )
        await self.session.commit()

    async def save_with_inbox_and_outbox(
        self,
        inbox_key: str,
        event_id: str,
        event_type: str,
        payment: Payment,
        routing_key: str,
        payload: dict,
    ) -> bool:
        self.session.add(
            PaymentInboxMessageModel(
                idempotency_key=inbox_key,
                event_id=event_id,
                event_type=event_type,
                status="PROCESSED",
                processed_at=datetime.now(timezone.utc),
            )
        )
        self.session.add(
            PaymentModel(
                id=payment.id,
                order_id=payment.order_id,
                user_id=payment.user_id,
                status=payment.status,
                amount=payment.amount,
                currency=payment.currency,
                processed_at=payment.processed_at,
            )
        )
        self.session.add(
            PaymentOutboxMessageModel(
                id=str(uuid4()),
                aggregate_id=payment.id,
                type="PaymentResult",
                routing_key=routing_key,
                payload=payload,
                status="PENDING",
                attempts=0,
                created_at=datetime.now(timezone.utc),
            )
        )

        try:
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback()
            return False

        return True

    async def find_pending_outbox_messages(self, limit: int = 20) -> list[OutboxMessage]:
        result = await self.session.execute(
            select(PaymentOutboxMessageModel)
            .where(PaymentOutboxMessageModel.status.in_(["PENDING", "FAILED"]))
            .order_by(PaymentOutboxMessageModel.created_at.asc())
            .limit(limit)
        )
        return [self.to_outbox(row) for row in result.scalars().all()]

    async def mark_outbox_published(self, message_id: str) -> None:
        row = await self.session.get(PaymentOutboxMessageModel, message_id)

        if not row:
            return

        row.status = "PUBLISHED"
        row.published_at = datetime.now(timezone.utc)
        row.last_error = None
        await self.session.commit()

    async def mark_outbox_failed(self, message_id: str, error: str) -> None:
        row = await self.session.get(PaymentOutboxMessageModel, message_id)

        if not row:
            return

        row.status = "FAILED"
        row.attempts += 1
        row.last_error = error
        await self.session.commit()

    async def find_all(self) -> list[Payment]:
        result = await self.session.execute(
            select(PaymentModel).order_by(PaymentModel.processed_at.desc())
        )
        return [self.to_domain(row) for row in result.scalars().all()]

    def to_domain(self, row: PaymentModel) -> Payment:
        return Payment(
            id=row.id,
            order_id=row.order_id,
            user_id=row.user_id,
            status=row.status,  # type: ignore[arg-type]
            amount=row.amount,
            currency=row.currency,
            processed_at=row.processed_at,
        )

    def to_outbox(self, row: PaymentOutboxMessageModel) -> OutboxMessage:
        return OutboxMessage(
            id=row.id,
            aggregate_id=row.aggregate_id,
            type=row.type,
            routing_key=row.routing_key,
            payload=row.payload,
            status=row.status,
            attempts=row.attempts,
            last_error=row.last_error,
            created_at=row.created_at,
            published_at=row.published_at,
        )
