from app.api.dto.user_dto import UserResponseDto
from app.application.password_service import PasswordService
from app.domain.entities.user import User
from app.domain.exceptions import UserNotFoundError
from app.domain.repositories.user_repository import PostgresUserRepository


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
    ) -> UserResponseDto:
        password_hash = self.password_service.hash_password(password)
        user = await self.repository.create(
            username=username,
            password_hash=password_hash,
            roles=roles,
        )
        return self.to_response(user)

    async def list_users(self) -> list[UserResponseDto]:
        users = await self.repository.list()
        return [self.to_response(user) for user in users]

    async def get_user(self, user_id: str) -> UserResponseDto:
        user = await self.repository.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id=user_id)
        return self.to_response(user)

    async def update_user(
        self,
        user_id: str,
        username: str | None = None,
        password: str | None = None,
        roles: tuple[str, ...] | None = None,
        is_active: bool | None = None,
    ) -> UserResponseDto:
        password_hash = None
        if password is not None:
            password_hash = self.password_service.hash_password(password)
        user = await self.repository.update(
            user_id=user_id,
            username=username,
            password_hash=password_hash,
            roles=roles,
            is_active=is_active,
        )
        return self.to_response(user)

    async def delete_user(self, user_id: str) -> None:
        await self.repository.delete(user_id)

    def to_response(self, user: User) -> UserResponseDto:
        return UserResponseDto(
            id=user.id,
            username=user.username,
            roles=list(user.roles),
            isActive=user.is_active,
            createdAt=user.created_at.isoformat(),
            updatedAt=user.updated_at.isoformat(),
        )
