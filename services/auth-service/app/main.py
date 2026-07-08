from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.administrator_routes import router as administrator_router
from app.api.auth_routes import router as auth_router
from app.api.buyer_routes import router as buyer_router
from app.api.exception_handlers import (
    administrator_already_exists_handler,
    administrator_not_found_handler,
    buyer_already_exists_handler,
    buyer_not_found_handler,
    invalid_bearer_token_handler,
    invalid_password_handler,
    missing_authorization_header_handler,
    seller_already_exists_handler,
    seller_not_found_handler,
    user_already_exists_handler,
    user_cannot_login_handler,
    user_not_found_handler,
)
from app.api.health_routes import router as health_router
from app.api.seller_routes import router as seller_router
from app.api.user_routes import router as user_router
from app.domain.exceptions import (
    AdministratorAlreadyExistsError,
    AdministratorNotFoundError,
    BuyerAlreadyExistsError,
    BuyerNotFoundError,
    InvalidBearerTokenError,
    InvalidPasswordError,
    MissingAuthorizationHeaderError,
    SellerAlreadyExistsError,
    SellerNotFoundError,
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
app.add_exception_handler(SellerAlreadyExistsError, seller_already_exists_handler)
app.add_exception_handler(SellerNotFoundError, seller_not_found_handler)
app.add_exception_handler(BuyerAlreadyExistsError, buyer_already_exists_handler)
app.add_exception_handler(BuyerNotFoundError, buyer_not_found_handler)
app.add_exception_handler(AdministratorAlreadyExistsError, administrator_already_exists_handler)
app.add_exception_handler(AdministratorNotFoundError, administrator_not_found_handler)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(seller_router)
app.include_router(buyer_router)
app.include_router(administrator_router)
