import { randomUUID } from 'crypto';

const gatewayUrl = process.env.GATEWAY_URL ?? 'http://localhost:3000';
const paymentUrl = process.env.PAYMENT_URL ?? 'http://localhost:3003';
const rabbitManagementUrl =
  process.env.RABBITMQ_MANAGEMENT_URL ?? 'http://localhost:15672';
const rabbitUser = process.env.RABBITMQ_USER ?? 'orderplatform';
const rabbitPassword = process.env.RABBITMQ_PASSWORD ?? 'orderplatform';

const duplicateCount = Number(process.env.DUPLICATE_COUNT ?? 2);

async function main() {
  await waitForHttp(`${gatewayUrl}/health`, 'gateway-service');
  await waitForHttp(`${paymentUrl}/health`, 'payment-service');
  await waitForHttp(`${rabbitManagementUrl}/api/overview`, 'rabbitmq-management', {
    authorization: basicAuth()
  });

  const createOrderPayload = {
    userId: `duplicate-test-${Date.now()}`,
    items: [
      {
        productId: 'product-1',
        quantity: 2
      }
    ]
  };

  const order = await postJson(`${gatewayUrl}/orders`, createOrderPayload);
  console.log(`Created order ${order.id}`);

  const orderCreatedEvent = {
    data: {
      orderId: order.id,
      userId: order.userId,
      items: order.items,
      totalAmount: order.totalAmount,
      currency: order.currency,
      createdAt: order.createdAt
    }
  };

  for (let index = 1; index <= duplicateCount; index += 1) {
    const event = {
      metadata: {
        eventId: randomUUID(),
        eventType: 'OrderCreated',
        aggregateId: order.id,
        occurredAt: new Date().toISOString(),
        correlationId: order.id
      },
      data: orderCreatedEvent.data
    };

    await publishOrderCreated(event);
    console.log(
      `Published duplicate order.created ${index}/${duplicateCount} with eventId ${event.metadata.eventId}`
    );
  }

  const duplicatePayments = await waitForDuplicatePayments(order.id);

  console.log('');
  console.log(`Payments found for order ${order.id}: ${duplicatePayments.length}`);
  for (const payment of duplicatePayments) {
    console.log(`- ${payment.paymentId} ${payment.status} ${payment.amount} ${payment.currency}`);
  }

  if (duplicatePayments.length > 1) {
    console.log('');
    console.log('Duplicate processing reproduced: payment-service created more than one payment.');
    console.log('This is the behavior that inbox/idempotency should fix next.');
    return;
  }

  throw new Error('Duplicate processing was not reproduced within the timeout.');
}

async function publishOrderCreated(event) {
  const url = `${rabbitManagementUrl}/api/exchanges/%2F/orderplatform.events/publish`;
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      authorization: basicAuth(),
      'content-type': 'application/json'
    },
    body: JSON.stringify({
      properties: {
        content_type: 'application/json',
        delivery_mode: 2
      },
      routing_key: 'order.created',
      payload: JSON.stringify(event),
      payload_encoding: 'string'
    })
  });

  if (!response.ok) {
    throw new Error(`RabbitMQ publish failed: HTTP ${response.status} ${await response.text()}`);
  }

  const result = await response.json();

  if (!result.routed) {
    throw new Error('RabbitMQ accepted the message, but it was not routed to a queue.');
  }
}

async function waitForDuplicatePayments(orderId) {
  const timeoutMs = Number(process.env.TIMEOUT_MS ?? 30000);
  const startedAt = Date.now();

  while (Date.now() - startedAt < timeoutMs) {
    const payments = await getJson(`${paymentUrl}/payments`);
    const matches = payments.filter((payment) => payment.orderId === orderId);

    if (matches.length > 1) {
      return matches;
    }

    await sleep(1000);
  }

  const payments = await getJson(`${paymentUrl}/payments`);
  return payments.filter((payment) => payment.orderId === orderId);
}

async function waitForHttp(url, name, headers = {}) {
  const timeoutMs = Number(process.env.READINESS_TIMEOUT_MS ?? 30000);
  const startedAt = Date.now();

  while (Date.now() - startedAt < timeoutMs) {
    try {
      const response = await fetch(url, { headers });

      if (response.ok) {
        return;
      }
    } catch {
      // Keep waiting.
    }

    await sleep(1000);
  }

  throw new Error(`${name} was not ready at ${url}`);
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'content-type': 'application/json'
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    throw new Error(`POST ${url} failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

async function getJson(url) {
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`GET ${url} failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

function basicAuth() {
  return `Basic ${Buffer.from(`${rabbitUser}:${rabbitPassword}`).toString('base64')}`;
}

function sleep(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
