# Bank1 Provider Test

This test verifies that Payment Service really calls the mock Bank1 provider.

## Run

Start the platform:

```bash
docker compose up --build
```

Run:

```bash
node tests/integration/bank1-provider/bank1-provider.mjs
```

Expected behavior:

```text
Bank1 healthy -> Payment status SUCCEEDED
Bank1 decline -> Payment status FAILED
Bank1 down    -> Payment request fails
```

The script resets Bank1 back to `healthy` at the end.
