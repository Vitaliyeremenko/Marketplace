const bank1Url = process.env.BANK1_URL ?? 'http://localhost:3005';
const paymentUrl = process.env.PAYMENT_URL ?? 'http://localhost:3003';

async function main() {
  await waitForHttp(`${bank1Url}/health`, 'bank1-service');
  await waitForHttp(`${paymentUrl}/health`, 'payment-service');

  try {
    await setBankMode('healthy');
    const successfulPayment = await createPayment(25);
    assertEqual(successfulPayment.status, 'SUCCEEDED', 'healthy bank payment status');
    console.log(`healthy mode: payment ${successfulPayment.paymentId} ${successfulPayment.status}`);

    await setBankMode('decline');
    const declinedPayment = await createPayment(25);
    assertEqual(declinedPayment.status, 'FAILED', 'decline bank payment status');
    console.log(`decline mode: payment ${declinedPayment.paymentId} ${declinedPayment.status}`);

    await setBankMode('down');
    const downResponse = await createPaymentRaw(25);

    if (downResponse.ok) {
      throw new Error('Expected payment request to fail while Bank1 is down.');
    }

    console.log(`down mode: payment request failed with HTTP ${downResponse.status}`);
    console.log('success: Bank1 modes are observable from Payment Service.');
  } finally {
    await setBankMode('healthy');
  }
}

async function setBankMode(mode) {
  const response = await fetch(`${bank1Url}/mode`, {
    method: 'POST',
    headers: {
      'content-type': 'application/json'
    },
    body: JSON.stringify({ mode })
  });

  if (!response.ok) {
    throw new Error(`Failed to set Bank1 mode ${mode}: HTTP ${response.status} ${await response.text()}`);
  }
}

async function createPayment(amount) {
  const response = await createPaymentRaw(amount);

  if (!response.ok) {
    throw new Error(`Payment request failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

function createPaymentRaw(amount) {
  return fetch(`${paymentUrl}/payments`, {
    method: 'POST',
    headers: {
      'content-type': 'application/json'
    },
    body: JSON.stringify({
      orderId: `bank1-test-order-${Date.now()}`,
      userId: 'bank1-test-user',
      amount,
      currency: 'USD'
    })
  });
}

async function waitForHttp(url, name) {
  const timeoutMs = Number(process.env.READINESS_TIMEOUT_MS ?? 30000);
  const startedAt = Date.now();

  while (Date.now() - startedAt < timeoutMs) {
    try {
      const response = await fetch(url);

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

function assertEqual(actual, expected, label) {
  if (actual !== expected) {
    throw new Error(`Expected ${label} to be ${expected}, got ${actual}.`);
  }
}

function sleep(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
