# Outbox Pattern

This project uses the outbox pattern to avoid losing important events when RabbitMQ or another service is temporarily unavailable.

## Problem

Without an outbox, a service can successfully save data to its database and then fail before publishing the event.

Example:

1. Order Service creates an order.
2. Order is saved as `PENDING`.
3. RabbitMQ is down.
4. `order.created` is not published.
5. Payment Service never receives the event.

The database state is now real, but the event is lost.

## Idea

Instead of publishing directly during the request, the service writes the business data and the event into the same database transaction.

Then a background publisher reads pending outbox messages and publishes them to RabbitMQ.

If publishing fails, the message stays in the database and is retried later.

## Order Service Flow

When a client creates an order:

1. Order Service creates an order with status `PENDING`.
2. Order Service saves the order in `orders`.
3. Order Service saves an `OrderCreated` event in `outbox_messages`.
4. Both writes happen in one Prisma transaction.
5. `OutboxPublisherService` polls pending outbox messages every 2 seconds.
6. It publishes the message to RabbitMQ with routing key `order.created`.
7. If publish succeeds, the outbox row becomes `PUBLISHED`.
8. If publish fails, the outbox row becomes `FAILED` and is retried.

Relevant files:

- `services/order-service/prisma/schema.prisma`
- `services/order-service/src/application/orders.service.ts`
- `services/order-service/src/application/outbox-publisher.service.ts`
- `services/order-service/src/infrastructure/prisma/prisma-order.repository.ts`
- `services/order-service/src/infrastructure/rabbitmq/rabbitmq.service.ts`

## Payment Service Flow

When Payment Service consumes `order.created`:

1. Payment Service creates a payment.
2. Payment Service saves the payment in `payments`.
3. Payment Service saves a payment result event in `payment_outbox_messages`.
4. The result event uses routing key:
   - `payment.succeeded`
   - `payment.failed`
5. A background publisher polls pending payment outbox messages.
6. It publishes payment result events to RabbitMQ.
7. Order Service consumes the payment result and updates order status.
8. Notification Service consumes successful payment results and sends email through MailHog.

Relevant files:

- `services/payment-service/app/application/payment_service.py`
- `services/payment-service/app/infrastructure/postgres/models.py`
- `services/payment-service/app/infrastructure/postgres/payment_repository.py`
- `services/payment-service/app/infrastructure/rabbitmq/rabbitmq_service.py`

## RabbitMQ Queues

The current event exchange is:

```text
orderplatform.events
```

Order events:

```text
order.created -> payment-service.order-created
```

Payment Service also has a dead letter queue for invalid `order.created` messages:

```text
payment-service.order-created
  x-dead-letter-exchange=orderplatform.events
  x-dead-letter-routing-key=order.created.dead

order.created.dead -> payment-service.order-created.dlq
```

Payment result events:

```text
payment.succeeded -> order-service.payment-results
payment.succeeded -> notification-service.payment-results

payment.failed -> order-service.payment-results
payment.failed -> notification-service.payment-results
```

Each consumer service has its own queue so every service receives the event.

## Local Failure Test

Start the platform:

```bash
docker compose up --build
```

Stop Payment Service:

```bash
docker compose stop payment-service
```

Create an order:

```bash
curl -X POST http://localhost:3000/orders \
  -H "Content-Type: application/json" \
  -d '{"userId":"user-1","items":[{"productId":"product-1","quantity":2}]}'
```

The order should be created as `PENDING`.

RabbitMQ should keep the message in:

```text
payment-service.order-created
```

Start Payment Service again:

```bash
docker compose up --build payment-service
```

Expected result:

1. Payment Service consumes the stored `order.created` message.
2. Payment Service creates a payment.
3. Payment Service publishes `payment.succeeded`.
4. Order Service updates the order to `PAID`.
5. Notification Service sends an email to MailHog.

Check state:

```bash
curl http://localhost:3000/orders
curl http://localhost:3003/payments
curl http://localhost:3004/notifications
```

Open MailHog:

```text
http://localhost:8025
```

## Current Limitation

This is a learning implementation. It retries failed outbox messages, but it does not yet implement:

- exponential backoff
- max retry policy
- tracing/correlation IDs
- cleanup/archiving of published outbox rows

Those are good next steps.

## Event Metadata

Events use an envelope shape:

```json
{
  "metadata": {
    "eventId": "uuid",
    "eventType": "OrderCreated",
    "aggregateId": "order-id",
    "occurredAt": "2026-06-15T00:00:00.000Z",
    "correlationId": "trace-or-request-id",
    "causationId": "previous-event-id"
  },
  "data": {
    "orderId": "order-id"
  }
}
```

`eventId` identifies a specific event message.

Business idempotency still needs a business key. For Payment, the key is:

```text
PAYMENT_FOR_ORDER:{orderId}
```

That protects the side effect: only one payment should be taken for one order, even if multiple `OrderCreated` events arrive with different `eventId` values.
