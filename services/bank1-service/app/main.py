import asyncio
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

BankMode = Literal["healthy", "decline", "slow", "down"]

app = FastAPI(title="Bank1 Mock Service", version="0.1.0")

current_mode: BankMode = "healthy"


class BankModeRequest(BaseModel):
    mode: BankMode


class BankModeResponse(BaseModel):
    mode: BankMode


class AuthorizePaymentRequest(BaseModel):
    orderId: str
    userId: str
    amount: float
    currency: str = "USD"


class AuthorizePaymentResponse(BaseModel):
    transactionId: str | None
    approved: bool
    reason: str | None = None
    processedAt: str


@app.get("/health")
async def health():
    if current_mode == "down":
        raise HTTPException(status_code=503, detail="Bank1 is switched off")

    return {"status": "ok", "mode": current_mode}


@app.get("/mode", response_model=BankModeResponse)
async def get_mode():
    return BankModeResponse(mode=current_mode)


@app.post("/mode", response_model=BankModeResponse)
async def set_mode(payload: BankModeRequest):
    global current_mode
    current_mode = payload.mode
    return BankModeResponse(mode=current_mode)


@app.post("/payments/authorize", response_model=AuthorizePaymentResponse)
async def authorize_payment(payload: AuthorizePaymentRequest):
    if current_mode == "down":
        raise HTTPException(status_code=503, detail="Bank1 is switched off")

    if current_mode == "slow":
        await asyncio.sleep(5)

    if current_mode == "decline" or payload.amount <= 0:
        return AuthorizePaymentResponse(
            transactionId=None,
            approved=False,
            reason="DECLINED_BY_BANK",
            processedAt=datetime.now(timezone.utc).isoformat(),
        )

    return AuthorizePaymentResponse(
        transactionId=f"bank1-{uuid4()}",
        approved=True,
        processedAt=datetime.now(timezone.utc).isoformat(),
    )
