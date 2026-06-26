# Bank1 Mock Provider

`bank1-service` is a small FastAPI mock for a future external payment provider.

Payment Service calls:

```text
POST http://bank1-service:8000/payments/authorize
```

Local browser/API port:

```text
http://localhost:3005
```

## Modes

Check current mode:

```bash
curl http://localhost:3005/mode
```

Set healthy mode:

```bash
curl -X POST http://localhost:3005/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"healthy"}'
```

Set decline mode:

```bash
curl -X POST http://localhost:3005/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"decline"}'
```

Set down mode:

```bash
curl -X POST http://localhost:3005/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"down"}'
```

Set slow mode:

```bash
curl -X POST http://localhost:3005/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"slow"}'
```

## Why This Helps

This lets us test different provider behaviors:

```text
healthy -> payment.succeeded
decline -> payment.failed
down    -> Payment consumer fails, RabbitMQ moves message to DLQ
slow    -> useful later for timeout / circuit breaker tests
```

## Circuit Breaker

Payment Service has an in-memory circuit breaker around the Bank1 client:

```text
services/payment-service/app/infrastructure/bank/bank1_client.py
services/payment-service/app/infrastructure/bank/circuit_breaker.py
```

The circuit has three states:

```text
CLOSED    -> normal calls to Bank1 are allowed
OPEN      -> Bank1 is considered unhealthy, calls fail fast
HALF_OPEN -> reset timeout passed, allow a trial call
```

Local Docker Compose demo values:

```text
BANK1_CIRCUIT_FAILURE_THRESHOLD=2
BANK1_CIRCUIT_RESET_TIMEOUT_SECONDS=5
```

Inspect current state:

```bash
curl http://localhost:3003/payments/provider/circuit
```

Run the circuit breaker test:

```bash
node tests/integration/bank1-circuit-breaker/bank1-circuit-breaker.mjs
```
