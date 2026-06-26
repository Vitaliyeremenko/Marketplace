from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

PaymentStatus = Literal["SUCCEEDED", "FAILED"]


@dataclass
class Payment:
    id: str
    order_id: str
    user_id: str
    status: PaymentStatus
    amount: float
    currency: str
    processed_at: datetime

    @classmethod
    def create(
        cls,
        order_id: str,
        user_id: str,
        amount: float,
        currency: str,
        status: PaymentStatus | None = None,
    ) -> "Payment":
        payment_status: PaymentStatus = status or ("SUCCEEDED" if amount > 0 else "FAILED")

        return cls(
            id=str(uuid4()),
            order_id=order_id,
            user_id=user_id,
            status=payment_status,
            amount=amount,
            currency=currency,
            processed_at=datetime.now(timezone.utc),
        )
