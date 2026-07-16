# Auth Service

Central authentication service placeholder for the marketplace platform.

Current capabilities:

- starts as a FastAPI service;
- exposes `GET /health`;
- stores users in the `auth-db` PostgreSQL database;
- manages PostgreSQL schema changes with Alembic migrations;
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

## Database migrations

Auth Service uses Alembic for PostgreSQL schema migrations. The container runs `alembic upgrade head` before starting Uvicorn.

To apply migrations manually from `services/auth-service`:

```bash
alembic upgrade head
```

To create a new migration after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe schema change"
```
