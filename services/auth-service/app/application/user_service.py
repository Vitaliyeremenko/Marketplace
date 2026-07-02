from app.application.password_service import PasswordService
from app.domain.entities.user import User
from app.infrastructure.postgres.user_repository import PostgresUserRepository


class UserService:
    def __init__(
        self,
        repository: PostgresUserRepository,
        password_service: PasswordService | None = None,
    ):
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_user(
        self,
        username: str,
        password: str,
        roles: tuple[str, ...] = ("customer",),
    ) -> User:
        password_hash = self.password_service.hash_password(password)
        return await self.repository.create(
            username=username,
            password_hash=password_hash,
            roles=roles,
        )

    async def list_users(self) -> list[User]:
        return await self.repository.list()

    async def get_user(self, user_id: str) -> User | None:
        return await self.repository.get(user_id)

    async def update_user(
        self,
        user_id: str,
        username: str | None = None,
        password: str | None = None,
        roles: tuple[str, ...] | None = None,
        is_active: bool | None = None,
    ) -> User:
        password_hash = None
        if password is not None:
            password_hash = self.password_service.hash_password(password)
        return await self.repository.update(
            user_id=user_id,
            username=username,
            password_hash=password_hash,
            roles=roles,
            is_active=is_active,
        )

    async def delete_user(self, user_id: str) -> None:
        await self.repository.delete(user_id)
