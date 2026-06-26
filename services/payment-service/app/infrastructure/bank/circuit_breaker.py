import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Literal, TypeVar

CircuitBreakerState = Literal["CLOSED", "OPEN", "HALF_OPEN"]
T = TypeVar("T")


class CircuitBreakerOpen(Exception):
    pass


@dataclass
class CircuitBreakerSnapshot:
    state: CircuitBreakerState
    failure_count: int
    failure_threshold: int
    reset_timeout_seconds: float
    opened_remaining_seconds: float


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int,
        reset_timeout_seconds: float,
        name: str,
    ):
        self.failure_threshold = failure_threshold
        self.reset_timeout_seconds = reset_timeout_seconds
        self.name = name
        self.state: CircuitBreakerState = "CLOSED"
        self.failure_count = 0
        self.opened_at: float | None = None
        self._lock = asyncio.Lock()

    async def call(self, operation: Callable[[], Awaitable[T]]) -> T:
        await self.before_call()

        try:
            result = await operation()
        except Exception:
            await self.record_failure()
            raise

        await self.record_success()
        return result

    async def before_call(self) -> None:
        async with self._lock:
            if self.state != "OPEN":
                return

            if self.opened_at is None:
                raise CircuitBreakerOpen(f"{self.name} circuit is open")

            elapsed = time.monotonic() - self.opened_at

            if elapsed >= self.reset_timeout_seconds:
                self.state = "HALF_OPEN"
                return

            raise CircuitBreakerOpen(f"{self.name} circuit is open")

    async def record_success(self) -> None:
        async with self._lock:
            self.state = "CLOSED"
            self.failure_count = 0
            self.opened_at = None

    async def record_failure(self) -> None:
        async with self._lock:
            self.failure_count += 1

            if self.state == "HALF_OPEN" or self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                self.opened_at = time.monotonic()

    def snapshot(self) -> CircuitBreakerSnapshot:
        remaining = 0.0

        if self.state == "OPEN" and self.opened_at is not None:
            elapsed = time.monotonic() - self.opened_at
            remaining = max(self.reset_timeout_seconds - elapsed, 0.0)

        return CircuitBreakerSnapshot(
            state=self.state,
            failure_count=self.failure_count,
            failure_threshold=self.failure_threshold,
            reset_timeout_seconds=self.reset_timeout_seconds,
            opened_remaining_seconds=remaining,
        )
