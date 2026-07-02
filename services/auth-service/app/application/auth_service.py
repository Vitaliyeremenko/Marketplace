from app.application.jwt_service import JwtService
from app.application.password_service import PasswordService
from app.domain.entities.user import User
from app.infrastructure.postgres.user_repository import PostgresUserRepository


class AuthService:
    def __init__(
        self,
        jwt_service: JwtService,
        user_repository: PostgresUserRepository,
        password_service: PasswordService | None = None,
    ):
        self.jwt_service = jwt_service
        self.user_repository = user_repository
        self.password_service = password_service or PasswordService()

    async def login(self, username: str, password: str) -> tuple[User, str, str]:
        user = await self.user_repository.get_by_username(username)
        password_hash = await self.user_repository.get_password_hash_by_username(username)
        if user is None or password_hash is None or not user.is_active:
            raise ValueError("Invalid credentials")
        if not self.password_service.verify_password(password, password_hash):
            raise ValueError("Invalid credentials")

        token, expires_at, token_id = self.jwt_service.issue_access_token(
            subject=user.id,
            username=user.username,
            roles=user.roles,
        )
        return user, token, expires_at.isoformat()

    def logout(self, token: str) -> None:
        claims = self.jwt_service.decode(token)
        self.jwt_service.revoke(claims["jti"])
