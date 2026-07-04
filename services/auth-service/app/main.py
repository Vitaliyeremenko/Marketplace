from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth_routes import router as auth_router
from app.api.exception_handlers import (
    invalid_bearer_token_handler,
    invalid_password_handler,
    missing_authorization_header_handler,
    user_already_exists_handler,
    user_cannot_login_handler,
    user_not_found_handler,
)
from app.api.health_routes import router as health_router
from app.api.user_routes import router as user_router
from app.domain.exceptions import (
    InvalidBearerTokenError,
    InvalidPasswordError,
    MissingAuthorizationHeaderError,
    UserAlreadyExistsError,
    UserCannotLoginError,
    UserNotFoundError,
)
from app.infrastructure.postgres.database import create_database_schema, dispose_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_database_schema()
    yield
    await dispose_engine()


app = FastAPI(title="Auth Service", version="0.1.0", lifespan=lifespan)
app.add_exception_handler(UserAlreadyExistsError, user_already_exists_handler)
app.add_exception_handler(UserNotFoundError, user_not_found_handler)
app.add_exception_handler(MissingAuthorizationHeaderError, missing_authorization_header_handler)
app.add_exception_handler(InvalidBearerTokenError, invalid_bearer_token_handler)
app.add_exception_handler(UserCannotLoginError, user_cannot_login_handler)
app.add_exception_handler(InvalidPasswordError, invalid_password_handler)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(user_router)
