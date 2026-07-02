# Auth Service

Central authentication service placeholder for the marketplace platform.

Current capabilities:

- starts as a FastAPI service;
- exposes `GET /health`;
- stores users in the `auth-db` PostgreSQL database;
- stores passwords as salted PBKDF2-SHA256 hashes;
- provides CRUD endpoints for users at `/users`;
- logs in a stored user via `POST /auth/login`;
- returns an HS256 JWT access token;
- logs out by revoking the current token identifier in memory via `POST /auth/logout`.

Create a user before logging in:

```json
POST /users
{
  "username": "demo@example.com",
  "password": "demo-password",
  "roles": ["customer"]
}
```

The service is intentionally small for now, but its boundaries leave room for future OIDC, Authorization Code + PKCE, JWKS publishing, refresh tokens, sessions/devices, and persistent revocation storage.
