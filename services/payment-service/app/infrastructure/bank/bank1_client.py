import os
from dataclasses import dataclass

import httpx

from app.infrastructure.bank.circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerOpen,
    CircuitBreakerSnapshot,
)


@dataclass
class BankPaymentResult:
    approved: bool
    transaction_id: str | None
    reason: str | None


class BankProviderUnavailable(Exception):
    pass


bank1_circuit_breaker = CircuitBreaker(
    failure_threshold=int(os.getenv("BANK1_CIRCUIT_FAILURE_THRESHOLD", "3")),
    reset_timeout_seconds=float(os.getenv("BANK1_CIRCUIT_RESET_TIMEOUT_SECONDS", "10")),
    name="Bank1",
)


class Bank1Client:
    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or os.getenv("BANK1_URL") or "http://localhost:8001").rstrip("/")

    async def authorize_payment(
        self,
        order_id: str,
        user_id: str,
        amount: float,
        currency: str,
    ) -> BankPaymentResult:
        try:
            payload = await bank1_circuit_breaker.call(
                lambda: self._authorize_payment(
                    order_id=order_id,
                    user_id=user_id,
                    amount=amount,
                    currency=currency,
                )
            )
        except CircuitBreakerOpen:
            raise
        except (httpx.HTTPError, httpx.TimeoutException) as error:
            raise BankProviderUnavailable("Bank1 payment authorization failed") from error

        return BankPaymentResult(
            approved=payload["approved"],
            transaction_id=payload.get("transactionId"),
            reason=payload.get("reason"),
        )

    def circuit_breaker_snapshot(self) -> CircuitBreakerSnapshot:
        return bank1_circuit_breaker.snapshot()

    async def _authorize_payment(
        self,
        order_id: str,
        user_id: str,
        amount: float,
        currency: str,
    ) -> dict:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.post(
                f"{self.base_url}/payments/authorize",
                json={
                    "orderId": order_id,
                    "userId": user_id,
                    "amount": amount,
                    "currency": currency,
                },
            )
            response.raise_for_status()
            return response.json()
