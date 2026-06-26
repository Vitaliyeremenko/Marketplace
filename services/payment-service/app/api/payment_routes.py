from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.dependencies import get_payment_service
from app.application.payment_service import PaymentService
from app.domain.entities.payment import Payment, PaymentStatus
from app.infrastructure.bank.bank1_client import (
    Bank1Client,
    BankProviderUnavailable,
)
from app.infrastructure.bank.circuit_breaker import CircuitBreakerOpen, CircuitBreakerState

router = APIRouter(prefix="/payments", tags=["payments"])


class CreatePaymentRequest(BaseModel):
    orderId: str
    userId: str
    amount: float
    currency: str = "USD"


class PaymentResponse(BaseModel):
    paymentId: str
    orderId: str
    status: PaymentStatus
    amount: float
    currency: str
    processedAt: str


class CircuitBreakerResponse(BaseModel):
    provider: str
    state: CircuitBreakerState
    failureCount: int
    failureThreshold: int
    resetTimeoutSeconds: float
    openedRemainingSeconds: float


@router.post("", response_model=PaymentResponse)
async def create_payment(
    payload: CreatePaymentRequest,
    payment_service: Annotated[PaymentService, Depends(get_payment_service)],
):
    try:
        payment = await payment_service.create_payment(
            order_id=payload.orderId,
            user_id=payload.userId,
            amount=payload.amount,
            currency=payload.currency,
        )
    except CircuitBreakerOpen as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except BankProviderUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return to_response(payment)


@router.get("", response_model=list[PaymentResponse])
async def list_payments(
    payment_service: Annotated[PaymentService, Depends(get_payment_service)],
):
    payments = await payment_service.list_payments()
    return [to_response(payment) for payment in payments]


@router.get("/provider/circuit", response_model=CircuitBreakerResponse)
async def get_provider_circuit():
    snapshot = Bank1Client().circuit_breaker_snapshot()

    return CircuitBreakerResponse(
        provider="bank1",
        state=snapshot.state,
        failureCount=snapshot.failure_count,
        failureThreshold=snapshot.failure_threshold,
        resetTimeoutSeconds=snapshot.reset_timeout_seconds,
        openedRemainingSeconds=round(snapshot.opened_remaining_seconds, 3),
    )


def to_response(payment: Payment) -> PaymentResponse:
    return PaymentResponse(
        paymentId=payment.id,
        orderId=payment.order_id,
        status=payment.status,
        amount=payment.amount,
        currency=payment.currency,
        processedAt=payment.processed_at.isoformat(),
    )
