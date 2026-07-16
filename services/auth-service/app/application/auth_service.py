from sqlalchemy.ext.asyncio import AsyncSession

from app.application.jwt_service import JwtService
from app.application.password_service import PasswordService
from app.domain.entities.user import User
from app.domain.exceptions import (
    InvalidBearerTokenError,
    InvalidPasswordError,
    MissingAuthorizationHeaderError,
    UserCannotLoginError,
)
from app.domain.repositories.user_repository import PostgresUserRepository


class AuthService:
    def __init__(
        self,
        session: AsyncSession,
        jwt_service: JwtService,
        user_repository: PostgresUserRepository,
        password_service: PasswordService | None = None,
    ):
        self.session = session
        self.jwt_service = jwt_service
        self.user_repository = user_repository
        self.password_service = password_service or PasswordService()

    def extract_bearer_token(self, authorization: str | None) -> str:
        if not authorization:
            raise MissingAuthorizationHeaderError()
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise InvalidBearerTokenError()
        return token

    async def login(self, username: str, password: str) -> tuple[User, str, str]:
        user = await self.user_repository.get_by_username(
            session=self.session,
            username=username,
        )

        password_hash = await self.user_repository.get_password_hash_by_username(
            session=self.session,
            username=username,
        )

        if user is None or password_hash is None or not user.is_active:
            raise UserCannotLoginError()
        if not self.password_service.verify_password(password, password_hash):
            raise InvalidPasswordError()

        token, expires_at, token_id = self.jwt_service.issue_access_token(
            subject=user.id,
            username=user.username,
            roles=user.roles,
        )
        return user, token, expires_at.isoformat()

    def logout(self, token: str) -> None:
        try:
            claims = self.jwt_service.decode(token)
        except ValueError as error:
            raise InvalidBearerTokenError() from error
        self.jwt_service.revoke(claims["jti"])
