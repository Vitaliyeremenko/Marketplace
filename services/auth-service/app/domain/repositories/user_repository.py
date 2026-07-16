from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User
from app.infrastructure.postgres.models import UserModel


class PostgresUserRepository:
    async def create(
        self,
        session: AsyncSession,
        username: str,
        password_hash: str,
        roles: tuple[str, ...],
    ) -> UserModel:
        model = UserModel(
            id=User.new_id(),
            username=username,
            password_hash=password_hash,
            roles=self._roles_to_storage(roles),
            is_active=True,
        )
        session.add(model)
        return model

    async def list(self, session: AsyncSession) -> list[User]:
        result = await session.execute(select(UserModel).order_by(UserModel.created_at))
        return [self.to_entity(model) for model in result.scalars().all()]

    async def get(self, session: AsyncSession, user_id: str) -> User | None:
        model = await session.get(UserModel, user_id)
        if model is None:
            return None
        return self.to_entity(model)

    async def get_by_username(
        self,
        session: AsyncSession,
        username: str,
    ) -> User | None:
        result = await session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return self.to_entity(model)

    async def get_password_hash_by_username(
        self,
        session: AsyncSession,
        username: str,
    ) -> str | None:
        result = await session.execute(
            select(UserModel.password_hash).where(UserModel.username == username)
        )
        return result.scalar_one_or_none()

    async def update(
        self,
        session: AsyncSession,
        user_id: str,
        username: str | None = None,
        password_hash: str | None = None,
        roles: tuple[str, ...] | None = None,
        is_active: bool | None = None,
    ) -> UserModel | None:
        model = await session.get(UserModel, user_id)
        if model is None:
            return None

        if username is not None and username != model.username:
            model.username = username
        if password_hash is not None:
            model.password_hash = password_hash
        if roles is not None:
            model.roles = self._roles_to_storage(roles)
        if is_active is not None:
            model.is_active = is_active
        return model

    async def delete(self, session: AsyncSession, user_id: str) -> bool:
        model = await session.get(UserModel, user_id)
        if model is None:
            return False
        await session.delete(model)
        return True

    @staticmethod
    def _roles_to_storage(roles: tuple[str, ...]) -> str:
        return ",".join(roles)

    @staticmethod
    def _roles_from_storage(roles: str) -> tuple[str, ...]:
        return tuple(role for role in roles.split(",") if role)

    def to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            username=model.username,
            roles=self._roles_from_storage(model.roles),
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
