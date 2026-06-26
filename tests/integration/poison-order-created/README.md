# Poison `OrderCreated` Test

This test verifies why the Payment Service needs a dead letter queue and confirms that invalid `order.created` messages are moved there.

It publishes a malformed `order.created` event that is missing:

```text
data.totalAmount
```

Payment Service needs `totalAmount` to create a payment, so this message cannot be processed successfully.

## Run

Start the platform:

```bash
docker compose up --build
```

Run the test:

```bash
node tests/integration/poison-order-created/poison-order-created.mjs
```

The script checks:

- RabbitMQ management is available
- Payment Service is available
- `payment-service.order-created` exists
- `payment-service.order-created.dlq` exists
- the bad message is moved to the DLQ

Watch Payment logs:

```bash
docker compose logs -f payment-service
```

## Why This Matters

Without a dead letter queue, a poison message is not easy to inspect later.

Depending on the consumer behavior, it may be:

- dropped after failure
- retried forever
- stuck as unacked
- hidden inside logs only

Payment consumer uses `requeue=False`. That means an invalid message is rejected instead of retried forever. With the queue DLQ settings enabled, RabbitMQ moves that rejected message into `payment-service.order-created.dlq`.

The better behavior is:

```text
invalid order.created
  -> payment-service.order-created
  -> processing fails
  -> payment-service.order-created.dlq
```

Then we can inspect failed messages separately without blocking good events.

## Expected After DLQ Is Added

After implementing DLQ, this same test should leave the bad message in a queue like:

```text
payment-service.order-created.dlq
```

and normal `order.created` messages should continue to process.

## If Startup Fails After Adding DLQ

RabbitMQ does not let us change queue arguments after a queue already exists.

If your old `payment-service.order-created` queue was created before DLQ settings, Payment Service can fail with an inequivalent arg / precondition error.

For local development, delete only this queue and restart Payment Service:

```bash
curl -u orderplatform:orderplatform \
  -X DELETE http://localhost:15672/api/queues/%2F/payment-service.order-created

docker compose up --build payment-service
```

RabbitMQ will recreate the queue with:

```text
x-dead-letter-exchange=orderplatform.events
x-dead-letter-routing-key=order.created.dead
```
