# Duplicate `OrderCreated` Integration Test

This script reproduces the missing inbox/idempotency problem.

It:

1. Creates an order through the gateway.
2. Publishes repeated `order.created` events to RabbitMQ with different `eventId` values but the same `orderId`.
3. Checks Payment Service for multiple payments with the same `orderId`.

## Run

Start the platform:

```bash
docker compose up --build
```

Run the test:

```bash
node tests/integration/duplicate-order-created/duplicate-order-created.mjs
```

Expected result after adding the inbox pattern:

```text
Duplicate processing was not reproduced within the timeout.
```

That means Payment Service skipped duplicate `order.created` events for the same `orderId`.

Payment uses this business idempotency key:

```text
PAYMENT_FOR_ORDER:{orderId}
```

So even if the repeated events have different `metadata.eventId` values, Payment should still process the payment operation once.

Before the inbox pattern, the expected result was:

```text
Duplicate processing reproduced: payment-service created more than one payment.
```

The inbox/idempotency table is what changes that behavior.

## Optional Settings

```bash
DUPLICATE_COUNT=3 node tests/integration/duplicate-order-created/duplicate-order-created.mjs
```

```bash
TIMEOUT_MS=60000 node tests/integration/duplicate-order-created/duplicate-order-created.mjs
```

The script uses these defaults:

```text
GATEWAY_URL=http://localhost:3000
PAYMENT_URL=http://localhost:3003
RABBITMQ_MANAGEMENT_URL=http://localhost:15672
RABBITMQ_USER=orderplatform
RABBITMQ_PASSWORD=orderplatform
DUPLICATE_COUNT=2
```
