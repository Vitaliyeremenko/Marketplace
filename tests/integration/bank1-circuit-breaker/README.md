# Bank1 Circuit Breaker Test

This test verifies the Payment Service circuit breaker around Bank1.

## Run

Start the platform:

```bash
docker compose up --build
```

Run:

```bash
node tests/integration/bank1-circuit-breaker/bank1-circuit-breaker.mjs
```

Expected behavior:

```text
Bank1 down
  -> first Payment call fails
  -> second Payment call fails
  -> circuit opens
  -> next Payment call fails fast without waiting for Bank1

Bank1 healthy again
  -> wait for reset timeout
  -> next Payment call is allowed as HALF_OPEN
  -> success closes the circuit
```

Docker Compose demo settings:

```text
BANK1_CIRCUIT_FAILURE_THRESHOLD=2
BANK1_CIRCUIT_RESET_TIMEOUT_SECONDS=5
```
