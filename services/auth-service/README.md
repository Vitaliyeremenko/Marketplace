# Auth Service

Central authentication service placeholder for the marketplace platform.

Current capabilities:

- starts as a FastAPI service;
- exposes `GET /health`;
- stores users in the `auth-db` PostgreSQL database;
- stores passwords as salted PBKDF2-SHA256 hashes;
- provides CRUD endpoints for users at `/users`;
- provides profile CRUD endpoints at `/sellers`, `/buyers`, and `/administrators`;
- logs in a stored user via `POST /auth/login`;
- returns an HS256 JWT access token;
- logs out by revoking the current token identifier in memory via `POST /auth/logout`.

## User and profile relationship

`users` is the shared authentication identity table. It stores credentials and auth-wide fields such as `username`, `password_hash`, `roles`, and `is_active`.

`sellers`, `buyers`, and `administrators` are one-to-one profile tables linked to `users.id` through `user_id`. Creating a seller, buyer, or administrator creates both:

1. a base `users` row with the proper role (`seller`, `buyer`, or `administrator`);
2. a role-specific profile row with marketplace fields.

Authentication always goes through the base `users` table, so every seller, buyer, and administrator can log in with the username/password created through its profile CRUD endpoint.

Create a buyer before logging in:

```json
POST /buyers
{
  "username": "buyer@example.com",
  "password": "demo-password",
  "fullName": "Demo Buyer"
}
```

The service is intentionally small for now, but its boundaries leave room for future OIDC, Authorization Code + PKCE, JWKS publishing, refresh tokens, sessions/devices, and persistent revocation storage.
