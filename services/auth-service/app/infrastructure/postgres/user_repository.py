from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User
from app.infrastructure.postgres.models import UserModel


class UserAlreadyExistsError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class PostgresUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, username: str, password_hash: str, roles: tuple[str, ...]) -> User:
        existing = await self.get_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError("User already exists")

        model = UserModel(
            id=User.new_id(),
            username=username,
            password_hash=password_hash,
            roles=self._roles_to_storage(roles),
            is_active=True,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def list(self) -> list[User]:
        result = await self.session.execute(select(UserModel).order_by(UserModel.created_at))
        return [self._to_entity(model) for model in result.scalars().all()]

    async def get(self, user_id: str) -> User | None:
        model = await self.session.get(UserModel, user_id)
        if model is None:
            return None
        return self._to_entity(model)

    async def get_by_username(self, username: str) -> User | None:
        result = await self.session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return self._to_entity(model)

    async def get_password_hash_by_username(self, username: str) -> str | None:
        result = await self.session.execute(
            select(UserModel.password_hash).where(UserModel.username == username)
        )
        return result.scalar_one_or_none()

    async def update(
        self,
        user_id: str,
        username: str | None = None,
        password_hash: str | None = None,
        roles: tuple[str, ...] | None = None,
        is_active: bool | None = None,
    ) -> User:
        model = await self.session.get(UserModel, user_id)
        if model is None:
            raise UserNotFoundError("User not found")

        if username is not None and username != model.username:
            existing = await self.get_by_username(username)
            if existing is not None:
                raise UserAlreadyExistsError("User already exists")
            model.username = username
        if password_hash is not None:
            model.password_hash = password_hash
        if roles is not None:
            model.roles = self._roles_to_storage(roles)
        if is_active is not None:
            model.is_active = is_active

        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def delete(self, user_id: str) -> None:
        model = await self.session.get(UserModel, user_id)
        if model is None:
            raise UserNotFoundError("User not found")
        await self.session.delete(model)
        await self.session.commit()

    @staticmethod
    def _roles_to_storage(roles: tuple[str, ...]) -> str:
        return ",".join(roles)

    @staticmethod
    def _roles_from_storage(roles: str) -> tuple[str, ...]:
        return tuple(role for role in roles.split(",") if role)

    def _to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            username=model.username,
            roles=self._roles_from_storage(model.roles),
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
