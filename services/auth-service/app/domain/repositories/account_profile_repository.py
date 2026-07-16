from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.account_profiles import Administrator, Buyer, Seller
from app.domain.entities.user import User
from app.infrastructure.postgres.models import (
    AdministratorModel,
    BuyerModel,
    SellerModel,
    UserModel,
)


class AccountProfileRepository:
    async def create_seller(
        self,
        session: AsyncSession,
        user_id: str,
        username: str,
        password_hash: str,
        roles: tuple[str, ...],
        company_name: str,
        tax_id: str | None,
        contact_phone: str | None,
        store_description: str | None,
    ) -> tuple[UserModel, SellerModel] | None:
        user = self._user_model(
            user_id,
            username,
            password_hash,
            roles
        )

        seller = SellerModel(
            id=User.new_id(),
            user_id=user.id,
            company_name=company_name,
            tax_id=tax_id,
            contact_phone=contact_phone,
            store_description=store_description,
        )

        session.add_all([user, seller])
        return user, seller

    async def list_sellers(self, session: AsyncSession) -> list[Seller]:
        result = await session.execute(
            select(SellerModel, UserModel)
            .join(UserModel, SellerModel.user_id == UserModel.id)
            .order_by(SellerModel.created_at)
        )
        return [self.to_seller_entity(seller, user) for seller, user in result.all()]

    async def get_seller(
        self,
        session: AsyncSession,
        seller_id: str,
    ) -> Seller | None:
        result = await session.execute(
            select(SellerModel, UserModel)
            .join(UserModel, SellerModel.user_id == UserModel.id)
            .where(SellerModel.id == seller_id)
        )
        row = result.one_or_none()
        return None if row is None else self.to_seller_entity(row[0], row[1])

    async def update_seller(
        self,
        session: AsyncSession,
        seller_id: str,
        company_name: str | None = None,
        tax_id: str | None = None,
        contact_phone: str | None = None,
        store_description: str | None = None,
        is_verified: bool | None = None,
        is_active: bool | None = None,
    ) -> tuple[UserModel, SellerModel] | None:
        seller = await session.get(SellerModel, seller_id)
        if seller is None:
            return None
        user = await session.get(UserModel, seller.user_id)
        if company_name is not None:
            seller.company_name = company_name
        if tax_id is not None:
            seller.tax_id = tax_id
        if contact_phone is not None:
            seller.contact_phone = contact_phone
        if store_description is not None:
            seller.store_description = store_description
        if is_verified is not None:
            seller.is_verified = is_verified
        if is_active is not None and user is not None:
            user.is_active = is_active
        return user, seller

    async def delete_seller(self, session: AsyncSession, seller_id: str) -> bool:
        seller = await session.get(SellerModel, seller_id)
        if seller is None:
            return False
        user = await session.get(UserModel, seller.user_id)
        await session.delete(seller)
        if user is not None:
            await session.delete(user)
        return True

    async def create_buyer(
        self,
        session: AsyncSession,
        user_id: str,
        username: str,
        password_hash: str,
        roles: tuple[str, ...],
        full_name: str,
        phone: str | None,
        shipping_address: str | None,
    ) -> tuple[UserModel, BuyerModel] | None:
        user = self._user_model(user_id, username, password_hash, roles)
        buyer = BuyerModel(
            id=User.new_id(),
            user_id=user.id,
            full_name=full_name,
            phone=phone,
            shipping_address=shipping_address,
        )
        session.add_all([user, buyer])
        return user, buyer

    async def list_buyers(self, session: AsyncSession) -> list[Buyer]:
        result = await session.execute(
            select(BuyerModel, UserModel)
            .join(UserModel, BuyerModel.user_id == UserModel.id)
            .order_by(BuyerModel.created_at)
        )
        return [self.to_buyer_entity(buyer, user) for buyer, user in result.all()]

    async def get_buyer(self, session: AsyncSession, buyer_id: str) -> Buyer | None:
        result = await session.execute(
            select(BuyerModel, UserModel)
            .join(UserModel, BuyerModel.user_id == UserModel.id)
            .where(BuyerModel.id == buyer_id)
        )
        row = result.one_or_none()
        return None if row is None else self.to_buyer_entity(row[0], row[1])

    async def update_buyer(
        self,
        session: AsyncSession,
        buyer_id: str,
        full_name: str | None = None,
        phone: str | None = None,
        shipping_address: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[UserModel, BuyerModel] | None:
        buyer = await session.get(BuyerModel, buyer_id)
        if buyer is None:
            return None
        user = await session.get(UserModel, buyer.user_id)
        if full_name is not None:
            buyer.full_name = full_name
        if phone is not None:
            buyer.phone = phone
        if shipping_address is not None:
            buyer.shipping_address = shipping_address
        if is_active is not None and user is not None:
            user.is_active = is_active
        return user, buyer

    async def delete_buyer(self, session: AsyncSession, buyer_id: str) -> bool:
        buyer = await session.get(BuyerModel, buyer_id)
        if buyer is None:
            return False
        user = await session.get(UserModel, buyer.user_id)
        await session.delete(buyer)
        if user is not None:
            await session.delete(user)
        return True

    async def create_administrator(
        self,
        session: AsyncSession,
        user_id: str,
        username: str,
        password_hash: str,
        roles: tuple[str, ...],
        full_name: str,
        permissions: tuple[str, ...],
        is_super_admin: bool,
    ) -> tuple[UserModel, AdministratorModel] | None:
        user = self._user_model(user_id, username, password_hash, roles)
        administrator = AdministratorModel(
            id=User.new_id(),
            user_id=user.id,
            full_name=full_name,
            permissions=self._tuple_to_storage(permissions),
            is_super_admin=is_super_admin,
        )
        session.add_all([user, administrator])
        return user, administrator

    async def list_administrators(self, session: AsyncSession) -> list[Administrator]:
        result = await session.execute(
            select(AdministratorModel, UserModel)
            .join(UserModel, AdministratorModel.user_id == UserModel.id)
            .order_by(AdministratorModel.created_at)
        )
        return [
            self.to_administrator_entity(administrator, user)
            for administrator, user in result.all()
        ]

    async def get_administrator(
        self,
        session: AsyncSession,
        administrator_id: str,
    ) -> Administrator | None:
        result = await session.execute(
            select(AdministratorModel, UserModel)
            .join(UserModel, AdministratorModel.user_id == UserModel.id)
            .where(AdministratorModel.id == administrator_id)
        )
        row = result.one_or_none()
        return None if row is None else self.to_administrator_entity(row[0], row[1])

    async def update_administrator(
        self,
        session: AsyncSession,
        administrator_id: str,
        full_name: str | None = None,
        permissions: tuple[str, ...] | None = None,
        is_super_admin: bool | None = None,
        is_active: bool | None = None,
    ) -> tuple[UserModel, AdministratorModel] | None:
        administrator = await session.get(AdministratorModel, administrator_id)
        if administrator is None:
            return None
        user = await session.get(UserModel, administrator.user_id)
        if full_name is not None:
            administrator.full_name = full_name
        if permissions is not None:
            administrator.permissions = self._tuple_to_storage(permissions)
        if is_super_admin is not None:
            administrator.is_super_admin = is_super_admin
        if is_active is not None and user is not None:
            user.is_active = is_active
        return user, administrator

    async def delete_administrator(
        self,
        session: AsyncSession,
        administrator_id: str,
    ) -> bool:
        administrator = await session.get(AdministratorModel, administrator_id)
        if administrator is None:
            return False
        user = await session.get(UserModel, administrator.user_id)
        await session.delete(administrator)
        if user is not None:
            await session.delete(user)
        return True

    async def get_user_by_username(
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
        return self._user_entity(model)

    def _user_model(
        self,
        user_id: str,
        username: str,
        password_hash: str,
        roles: tuple[str, ...],
    ) -> UserModel:
        return UserModel(
            id=user_id,
            username=username,
            password_hash=password_hash,
            roles=self._tuple_to_storage(roles),
            is_active=True,
        )

    @staticmethod
    def _tuple_to_storage(values: tuple[str, ...]) -> str:
        return ",".join(values)

    @staticmethod
    def _tuple_from_storage(values: str) -> tuple[str, ...]:
        return tuple(value for value in values.split(",") if value)

    def _user_entity(self, user: UserModel) -> User:
        return User(
            id=user.id,
            username=user.username,
            roles=self._tuple_from_storage(user.roles),
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    def to_seller_entity(self, seller: SellerModel, user: UserModel) -> Seller:
        return Seller(
            id=seller.id,
            user=self._user_entity(user),
            company_name=seller.company_name,
            tax_id=seller.tax_id,
            contact_phone=seller.contact_phone,
            store_description=seller.store_description,
            is_verified=seller.is_verified,
            created_at=seller.created_at,
            updated_at=seller.updated_at,
        )

    def to_buyer_entity(self, buyer: BuyerModel, user: UserModel) -> Buyer:
        return Buyer(
            id=buyer.id,
            user=self._user_entity(user),
            full_name=buyer.full_name,
            phone=buyer.phone,
            shipping_address=buyer.shipping_address,
            created_at=buyer.created_at,
            updated_at=buyer.updated_at,
        )

    def to_administrator_entity(
        self,
        administrator: AdministratorModel,
        user: UserModel,
    ) -> Administrator:
        return Administrator(
            id=administrator.id,
            user=self._user_entity(user),
            full_name=administrator.full_name,
            permissions=self._tuple_from_storage(administrator.permissions),
            is_super_admin=administrator.is_super_admin,
            created_at=administrator.created_at,
            updated_at=administrator.updated_at,
        )
