from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dto.user_dto import CreateUserDto, UpdateUserDto, UserResponseDto
from app.application.password_service import PasswordService
from app.domain.entities.user import User
from app.domain.exceptions import UserAlreadyExistsError, UserNotFoundError
from app.domain.repositories.user_repository import PostgresUserRepository
from app.infrastructure.postgres.models import UserModel


class UserService:
    def __init__(
        self,
        session: AsyncSession,
        repository: PostgresUserRepository,
        password_service: PasswordService | None = None,
    ):
        self.session = session
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_user(self, payload: CreateUserDto) -> UserResponseDto:
        existing = await self.repository.get_by_username(
            session=self.session,
            username=payload.username,
        )

        if existing is not None:
            raise UserAlreadyExistsError(username=payload.username)

        model = await self.repository.create(
            session=self.session,
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=tuple(payload.roles),
        )

        user = await self._save_user(model)
        return self.to_response(user)

    async def list_users(self) -> list[UserResponseDto]:
        users = await self.repository.list(self.session)
        return [self.to_response(user) for user in users]

    async def get_user(self, user_id: str) -> UserResponseDto:
        user = await self.repository.get(self.session, user_id)
        if user is None:
            raise UserNotFoundError(user_id=user_id)
        return self.to_response(user)

    async def update_user(
        self,
        user_id: str,
        payload: UpdateUserDto,
    ) -> UserResponseDto:
        current = await self.repository.get(self.session, user_id)
        if current is None:
            raise UserNotFoundError(user_id=user_id)
        if payload.username is not None and payload.username != current.username:
            existing = await self.repository.get_by_username(
                session=self.session,
                username=payload.username,
            )
            if existing is not None:
                raise UserAlreadyExistsError(username=payload.username)

        password_hash = None
        if payload.password is not None:
            password_hash = self.password_service.hash_password(payload.password)

        model = await self.repository.update(
            session=self.session,
            user_id=user_id,
            username=payload.username,
            password_hash=password_hash,
            roles=tuple(payload.roles) if payload.roles is not None else None,
            is_active=payload.isActive,
        )

        if model is None:
            raise UserNotFoundError(user_id=user_id)

        user = await self._save_user(model)
        return self.to_response(user)

    async def delete_user(self, user_id: str) -> None:
        deleted = await self.repository.delete(self.session, user_id)
        if not deleted:
            raise UserNotFoundError(user_id=user_id)
        await self.session.commit()

    async def _save_user(self, model: UserModel) -> User:
        await self.session.commit()
        await self.session.refresh(model)
        return self.repository.to_entity(model)

    def to_response(self, user: User) -> UserResponseDto:
        return UserResponseDto(
            id=user.id,
            username=user.username,
            roles=list(user.roles),
            isActive=user.is_active,
            createdAt=user.created_at.isoformat(),
            updatedAt=user.updated_at.isoformat(),
        )
