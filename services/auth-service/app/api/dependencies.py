import os
from functools import lru_cache
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.account_profile_service import AdministratorService, BuyerService, SellerService
from app.application.auth_service import AuthService
from app.application.jwt_service import JwtService
from app.application.password_service import PasswordService
from app.application.user_service import UserService
from app.domain.repositories.account_profile_repository import AccountProfileRepository
from app.infrastructure.postgres.database import async_session_factory
from app.domain.repositories.user_repository import PostgresUserRepository


@lru_cache
def get_jwt_service() -> JwtService:
    return JwtService(
        issuer=os.getenv("AUTH_ISSUER", "http://localhost:3006"),
        audience=os.getenv("AUTH_AUDIENCE", "marketplace"),
        secret=os.getenv("AUTH_JWT_SECRET", "dev-auth-secret-change-me"),
        ttl_seconds=int(os.getenv("AUTH_ACCESS_TOKEN_TTL_SECONDS", "900")),
    )


@lru_cache
def get_password_service() -> PasswordService:
    return PasswordService()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


async def get_auth_service() -> AsyncGenerator[AuthService, None]:
    async with async_session_factory() as session:
        repository = PostgresUserRepository(session=session)
        yield AuthService(
            jwt_service=get_jwt_service(),
            user_repository=repository,
            password_service=get_password_service(),
        )


async def get_user_service() -> AsyncGenerator[UserService, None]:
    async with async_session_factory() as session:
        repository = PostgresUserRepository(session=session)
        yield UserService(
            repository=repository,
            password_service=get_password_service(),
        )


async def get_seller_service() -> AsyncGenerator[SellerService, None]:
    async with async_session_factory() as session:
        repository = AccountProfileRepository(session=session)
        yield SellerService(
            repository=repository,
            password_service=get_password_service(),
        )


async def get_buyer_service() -> AsyncGenerator[BuyerService, None]:
    async with async_session_factory() as session:
        repository = AccountProfileRepository(session=session)
        yield BuyerService(
            repository=repository,
            password_service=get_password_service(),
        )


async def get_administrator_service() -> AsyncGenerator[AdministratorService, None]:
    async with async_session_factory() as session:
        repository = AccountProfileRepository(session=session)
        yield AdministratorService(
            repository=repository,
            password_service=get_password_service(),
        )
