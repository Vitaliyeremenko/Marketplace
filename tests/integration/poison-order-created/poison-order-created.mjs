import { randomUUID } from 'crypto';

const rabbitManagementUrl =
  process.env.RABBITMQ_MANAGEMENT_URL ?? 'http://localhost:15672';
const rabbitUser = process.env.RABBITMQ_USER ?? 'orderplatform';
const rabbitPassword = process.env.RABBITMQ_PASSWORD ?? 'orderplatform';

const queueName = process.env.QUEUE_NAME ?? 'payment-service.order-created';
const dlqName = process.env.DLQ_NAME ?? 'payment-service.order-created.dlq';
const paymentUrl = process.env.PAYMENT_URL ?? 'http://localhost:3003';

async function main() {
  await waitForHttp(`${rabbitManagementUrl}/api/overview`, 'rabbitmq-management', {
    authorization: basicAuth()
  });
  await waitForHttp(`${paymentUrl}/health`, 'payment-service');

  const before = await getQueue(queueName);
  const dlqBefore = await getQueueOrNull(dlqName);
  console.log(queueSummary('Before publish', before));
  console.log(dlqBefore ? queueSummary('DLQ before publish', dlqBefore) : `DLQ before publish: ${dlqName} missing`);

  const poisonEvent = {
    metadata: {
      eventId: randomUUID(),
      eventType: 'OrderCreated',
      aggregateId: `poison-order-${Date.now()}`,
      occurredAt: new Date().toISOString(),
      correlationId: randomUUID()
    },
    data: {
      orderId: `poison-order-${Date.now()}`,
      userId: 'poison-user',
      items: [
        {
          productId: 'product-1',
          quantity: 2
        }
      ],
      currency: 'USD',
      createdAt: new Date().toISOString()
    }
  };

  console.log('');
  console.log('Publishing poison order.created event without data.totalAmount');
  await publishOrderCreated(poisonEvent);

  await sleep(Number(process.env.OBSERVE_MS ?? 5000));

  const after = await getQueue(queueName);
  console.log(queueSummary('After observe window', after));

  const dlqAfter = await getQueueOrNull(dlqName);
  console.log('');

  if (!dlqAfter) {
    console.log('DLQ gap reproduced: no DLQ exists and the bad message is not inspectable later.');
    console.log('');
    console.log('What to look for:');
    console.log('- payment-service logs should show a processing error for missing totalAmount.');
    console.log('- without DLQ, the bad message is not preserved in a dedicated failed-message queue.');
    console.log('- after DLQ is added, this same test should put the message into a *.dlq queue.');
    return;
  }

  console.log(queueSummary('DLQ after observe window', dlqAfter));

  if (after.messages_ready > before.messages_ready) {
    throw new Error(
      `Poison message is still ready in ${queueName}; payment-service may not be consuming it.`
    );
  }

  if (after.messages_unacknowledged > 0) {
    throw new Error(
      `Poison message is still unacked in ${queueName}; wait and inspect payment-service logs.`
    );
  }

  const beforeDlqTotal = dlqBefore?.messages ?? 0;
  const addedToDlq = dlqAfter.messages > beforeDlqTotal;

  if (!addedToDlq) {
    throw new Error(
      `Expected ${dlqName} to receive the poison message, but total stayed at ${dlqAfter.messages}.`
    );
  }

  console.log(`Success: poison message was moved to ${dlqName}.`);
  console.log('Open RabbitMQ management UI and inspect the DLQ to see the failed payload.');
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

async function getQueue(name) {
  const encodedName = encodeURIComponent(name);
  const response = await fetch(`${rabbitManagementUrl}/api/queues/%2F/${encodedName}`, {
    headers: {
      authorization: basicAuth()
    }
  });

  if (!response.ok) {
    throw new Error(`Queue ${name} request failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

async function getQueueOrNull(name) {
  const encodedName = encodeURIComponent(name);
  const response = await fetch(`${rabbitManagementUrl}/api/queues/%2F/${encodedName}`, {
    headers: {
      authorization: basicAuth()
    }
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    throw new Error(`Queue ${name} request failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

function queueSummary(label, queue) {
  return [
    `${label}: ${queue.name}`,
    `ready=${queue.messages_ready}`,
    `unacked=${queue.messages_unacknowledged}`,
    `total=${queue.messages}`,
    `consumers=${queue.consumers}`
  ].join(' ');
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
