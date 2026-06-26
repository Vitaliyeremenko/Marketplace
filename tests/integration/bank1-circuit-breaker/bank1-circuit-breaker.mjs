const bank1Url = process.env.BANK1_URL ?? 'http://localhost:3005';
const paymentUrl = process.env.PAYMENT_URL ?? 'http://localhost:3003';

async function main() {
  await waitForHttp(`${paymentUrl}/health`, 'payment-service');
  await setBankMode('healthy');
  await closeCircuitIfNeeded();

  try {
    await setBankMode('down');

    const firstFailure = await createPaymentRaw();
    console.log(`first Bank1 failure: HTTP ${firstFailure.status}`);

    const secondFailure = await createPaymentRaw();
    console.log(`second Bank1 failure: HTTP ${secondFailure.status}`);

    const openCircuit = await getCircuit();
    console.log(`circuit after failures: ${openCircuit.state}`);
    assertEqual(openCircuit.state, 'OPEN', 'circuit state after failures');

    const fastFailure = await createPaymentRaw();
    const fastFailureText = await fastFailure.text();
    console.log(`open circuit fast failure: HTTP ${fastFailure.status} ${fastFailureText}`);

    if (!fastFailureText.includes('circuit is open')) {
      throw new Error('Expected third payment to fail fast because the circuit is open.');
    }

    await setBankMode('healthy');
    await sleep((openCircuit.openedRemainingSeconds + 1) * 1000);

    const recoveryPayment = await createPayment();
    console.log(`half-open recovery payment: ${recoveryPayment.paymentId} ${recoveryPayment.status}`);
    assertEqual(recoveryPayment.status, 'SUCCEEDED', 'recovery payment status');

    const closedCircuit = await getCircuit();
    console.log(`circuit after recovery: ${closedCircuit.state}`);
    assertEqual(closedCircuit.state, 'CLOSED', 'circuit state after recovery');

    console.log('success: Bank1 circuit breaker opens and recovers.');
  } finally {
    await setBankMode('healthy');
  }
}

async function closeCircuitIfNeeded() {
  const circuit = await getCircuit();

  if (circuit.state !== 'OPEN') {
    return;
  }

  await sleep((circuit.openedRemainingSeconds + 1) * 1000);
  await createPayment();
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

async function getCircuit() {
  const response = await fetch(`${paymentUrl}/payments/provider/circuit`);

  if (!response.ok) {
    throw new Error(`Failed to read circuit: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

async function createPayment() {
  const response = await createPaymentRaw();

  if (!response.ok) {
    throw new Error(`Payment request failed: HTTP ${response.status} ${await response.text()}`);
  }

  return response.json();
}

function createPaymentRaw() {
  return fetch(`${paymentUrl}/payments`, {
    method: 'POST',
    headers: {
      'content-type': 'application/json'
    },
    body: JSON.stringify({
      orderId: `bank1-circuit-test-order-${Date.now()}-${Math.random()}`,
      userId: 'bank1-circuit-test-user',
      amount: 25,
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
