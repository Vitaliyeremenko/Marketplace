import logging

from app.domain.entities.payment import Payment
from app.infrastructure.bank.bank1_client import Bank1Client
from app.infrastructure.postgres.payment_repository import PostgresPaymentRepository

logger = logging.getLogger("payment-service")


class PaymentService:
    def __init__(
        self,
        repository: PostgresPaymentRepository,
        bank_client: Bank1Client | None = None,
    ):
        self.repository = repository
        self.bank_client = bank_client or Bank1Client()

    async def create_payment(
        self,
        order_id: str,
        user_id: str,
        amount: float,
        currency: str,
    ) -> Payment:
        logger.info(
            "Received payment request for order %s, user %s, amount %.2f %s",
            order_id,
            user_id,
            amount,
            currency,
        )

        bank_result = await self.bank_client.authorize_payment(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
        )
        payment = Payment.create(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
            status="SUCCEEDED" if bank_result.approved else "FAILED",
        )
        await self.repository.save_with_outbox(
            payment=payment,
            routing_key=(
                "payment.succeeded"
                if payment.status == "SUCCEEDED"
                else "payment.failed"
            ),
            payload={
                "paymentId": payment.id,
                "orderId": payment.order_id,
                "userId": payment.user_id,
                "status": payment.status,
                "amount": payment.amount,
                "currency": payment.currency,
                "processedAt": payment.processed_at.isoformat(),
            },
        )

        logger.info(
            "Processed payment %s for order %s with status %s via Bank1 transaction %s",
            payment.id,
            payment.order_id,
            payment.status,
            bank_result.transaction_id,
        )
        return payment

    async def create_payment_for_order_created(
        self,
        event_id: str,
        correlation_id: str,
        order_id: str,
        user_id: str,
        amount: float,
        currency: str,
    ) -> Payment | None:
        logger.info(
            "Received OrderCreated event for order %s, user %s, amount %.2f %s",
            order_id,
            user_id,
            amount,
            currency,
        )

        bank_result = await self.bank_client.authorize_payment(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
        )
        payment = Payment.create(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
            status="SUCCEEDED" if bank_result.approved else "FAILED",
        )
        was_processed = await self.repository.save_with_inbox_and_outbox(
            inbox_key=f"PAYMENT_FOR_ORDER:{order_id}",
            event_id=event_id,
            event_type="OrderCreated",
            payment=payment,
            routing_key=(
                "payment.succeeded"
                if payment.status == "SUCCEEDED"
                else "payment.failed"
            ),
            payload={
                "metadata": {
                    "eventId": f"payment-{payment.id}",
                    "eventType": (
                        "PaymentSucceeded"
                        if payment.status == "SUCCEEDED"
                        else "PaymentFailed"
                    ),
                    "aggregateId": payment.id,
                    "occurredAt": payment.processed_at.isoformat(),
                    "correlationId": correlation_id,
                    "causationId": event_id,
                },
                "data": {
                    "paymentId": payment.id,
                    "orderId": payment.order_id,
                    "userId": payment.user_id,
                    "status": payment.status,
                    "amount": payment.amount,
                    "currency": payment.currency,
                    "processedAt": payment.processed_at.isoformat(),
                },
            },
        )

        if not was_processed:
            logger.warning(
                "Skipping duplicate OrderCreated event for order %s",
                order_id,
            )
            return None

        logger.info(
            "Processed payment %s for order %s with status %s via Bank1 transaction %s",
            payment.id,
            payment.order_id,
            payment.status,
            bank_result.transaction_id,
        )
        return payment

    async def list_payments(self) -> list[Payment]:
        return await self.repository.find_all()
