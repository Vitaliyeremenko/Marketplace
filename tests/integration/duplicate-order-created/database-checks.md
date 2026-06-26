# Database Checks For Duplicate Payments

Use these queries after running:

```bash
node tests/integration/duplicate-order-created/duplicate-order-created.mjs
```

## Open Payment Database

```bash
docker compose exec payment-db psql -U payment_user -d payment_db
```

## See Recent Payments

```sql
SELECT id, order_id, user_id, status, amount, currency, processed_at
FROM payments
ORDER BY processed_at DESC;
```

## Find Orders With Duplicate Payments

```sql
SELECT order_id, COUNT(*) AS payment_count
FROM payments
GROUP BY order_id
HAVING COUNT(*) > 1;
```

After the inbox pattern is working, the test order should not appear in this result.

## Inspect Payment Inbox

```sql
SELECT idempotency_key, event_id, event_type, status, processed_at
FROM payment_inbox_messages
ORDER BY processed_at DESC;
```

For `OrderCreated`, `idempotency_key` is currently:

```text
PAYMENT_FOR_ORDER:{orderId}
```

The inbox also stores `event_id` for audit/event-level deduplication metadata.

## Inspect One Duplicated Order

Replace `PASTE_ORDER_ID_HERE` with the order id from the test output.

```sql
SELECT id, order_id, status, amount, currency, processed_at
FROM payments
WHERE order_id = 'PASTE_ORDER_ID_HERE'
ORDER BY processed_at;
```

## Inspect Payment Outbox

```sql
SELECT id, aggregate_id, routing_key, status, attempts, created_at, published_at
FROM payment_outbox_messages
ORDER BY created_at DESC;
```

## Exit psql

```sql
\q
```
