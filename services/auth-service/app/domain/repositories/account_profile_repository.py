from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.account_profiles import Administrator, Buyer, Seller
from app.domain.entities.user import User
from app.domain.exceptions import (
    AdministratorAlreadyExistsError,
    AdministratorNotFoundError,
    BuyerAlreadyExistsError,
    BuyerNotFoundError,
    SellerAlreadyExistsError,
    SellerNotFoundError,
)
from app.infrastructure.postgres.models import (
    AdministratorModel,
    BuyerModel,
    SellerModel,
    UserModel,
)


class AccountProfileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_seller(self, user_id: str, username: str, password_hash: str, roles: tuple[str, ...], company_name: str, tax_id: str | None, contact_phone: str | None, store_description: str | None) -> Seller:
        await self._ensure_username_available(username, SellerAlreadyExistsError)
        user = UserModel(id=user_id, username=username, password_hash=password_hash, roles=self._tuple_to_storage(roles), is_active=True)
        seller = SellerModel(id=User.new_id(), user_id=user.id, company_name=company_name, tax_id=tax_id, contact_phone=contact_phone, store_description=store_description)
        self.session.add_all([user, seller])
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(seller)
        return self._seller_entity(seller, user)

    async def list_sellers(self) -> list[Seller]:
        result = await self.session.execute(select(SellerModel, UserModel).join(UserModel, SellerModel.user_id == UserModel.id).order_by(SellerModel.created_at))
        return [self._seller_entity(seller, user) for seller, user in result.all()]

    async def get_seller(self, seller_id: str) -> Seller | None:
        result = await self.session.execute(select(SellerModel, UserModel).join(UserModel, SellerModel.user_id == UserModel.id).where(SellerModel.id == seller_id))
        row = result.one_or_none()
        return None if row is None else self._seller_entity(row[0], row[1])

    async def update_seller(self, seller_id: str, company_name: str | None = None, tax_id: str | None = None, contact_phone: str | None = None, store_description: str | None = None, is_verified: bool | None = None, is_active: bool | None = None) -> Seller:
        seller = await self.session.get(SellerModel, seller_id)
        if seller is None:
            raise SellerNotFoundError(seller_id=seller_id)
        user = await self.session.get(UserModel, seller.user_id)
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
        await self.session.commit()
        await self.session.refresh(seller)
        await self.session.refresh(user)
        return self._seller_entity(seller, user)

    async def delete_seller(self, seller_id: str) -> None:
        seller = await self.session.get(SellerModel, seller_id)
        if seller is None:
            raise SellerNotFoundError(seller_id=seller_id)
        user = await self.session.get(UserModel, seller.user_id)
        await self.session.delete(seller)
        if user is not None:
            await self.session.delete(user)
        await self.session.commit()

    async def create_buyer(self, user_id: str, username: str, password_hash: str, roles: tuple[str, ...], full_name: str, phone: str | None, shipping_address: str | None) -> Buyer:
        await self._ensure_username_available(username, BuyerAlreadyExistsError)
        user = UserModel(id=user_id, username=username, password_hash=password_hash, roles=self._tuple_to_storage(roles), is_active=True)
        buyer = BuyerModel(id=User.new_id(), user_id=user.id, full_name=full_name, phone=phone, shipping_address=shipping_address)
        self.session.add_all([user, buyer])
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(buyer)
        return self._buyer_entity(buyer, user)

    async def list_buyers(self) -> list[Buyer]:
        result = await self.session.execute(select(BuyerModel, UserModel).join(UserModel, BuyerModel.user_id == UserModel.id).order_by(BuyerModel.created_at))
        return [self._buyer_entity(buyer, user) for buyer, user in result.all()]

    async def get_buyer(self, buyer_id: str) -> Buyer | None:
        result = await self.session.execute(select(BuyerModel, UserModel).join(UserModel, BuyerModel.user_id == UserModel.id).where(BuyerModel.id == buyer_id))
        row = result.one_or_none()
        return None if row is None else self._buyer_entity(row[0], row[1])

    async def update_buyer(self, buyer_id: str, full_name: str | None = None, phone: str | None = None, shipping_address: str | None = None, is_active: bool | None = None) -> Buyer:
        buyer = await self.session.get(BuyerModel, buyer_id)
        if buyer is None:
            raise BuyerNotFoundError(buyer_id=buyer_id)
        user = await self.session.get(UserModel, buyer.user_id)
        if full_name is not None:
            buyer.full_name = full_name
        if phone is not None:
            buyer.phone = phone
        if shipping_address is not None:
            buyer.shipping_address = shipping_address
        if is_active is not None and user is not None:
            user.is_active = is_active
        await self.session.commit()
        await self.session.refresh(buyer)
        await self.session.refresh(user)
        return self._buyer_entity(buyer, user)

    async def delete_buyer(self, buyer_id: str) -> None:
        buyer = await self.session.get(BuyerModel, buyer_id)
        if buyer is None:
            raise BuyerNotFoundError(buyer_id=buyer_id)
        user = await self.session.get(UserModel, buyer.user_id)
        await self.session.delete(buyer)
        if user is not None:
            await self.session.delete(user)
        await self.session.commit()

    async def create_administrator(self, user_id: str, username: str, password_hash: str, roles: tuple[str, ...], full_name: str, permissions: tuple[str, ...], is_super_admin: bool) -> Administrator:
        await self._ensure_username_available(username, AdministratorAlreadyExistsError)
        user = UserModel(id=user_id, username=username, password_hash=password_hash, roles=self._tuple_to_storage(roles), is_active=True)
        administrator = AdministratorModel(id=User.new_id(), user_id=user.id, full_name=full_name, permissions=self._tuple_to_storage(permissions), is_super_admin=is_super_admin)
        self.session.add_all([user, administrator])
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(administrator)
        return self._administrator_entity(administrator, user)

    async def list_administrators(self) -> list[Administrator]:
        result = await self.session.execute(select(AdministratorModel, UserModel).join(UserModel, AdministratorModel.user_id == UserModel.id).order_by(AdministratorModel.created_at))
        return [self._administrator_entity(administrator, user) for administrator, user in result.all()]

    async def get_administrator(self, administrator_id: str) -> Administrator | None:
        result = await self.session.execute(select(AdministratorModel, UserModel).join(UserModel, AdministratorModel.user_id == UserModel.id).where(AdministratorModel.id == administrator_id))
        row = result.one_or_none()
        return None if row is None else self._administrator_entity(row[0], row[1])

    async def update_administrator(self, administrator_id: str, full_name: str | None = None, permissions: tuple[str, ...] | None = None, is_super_admin: bool | None = None, is_active: bool | None = None) -> Administrator:
        administrator = await self.session.get(AdministratorModel, administrator_id)
        if administrator is None:
            raise AdministratorNotFoundError(administrator_id=administrator_id)
        user = await self.session.get(UserModel, administrator.user_id)
        if full_name is not None:
            administrator.full_name = full_name
        if permissions is not None:
            administrator.permissions = self._tuple_to_storage(permissions)
        if is_super_admin is not None:
            administrator.is_super_admin = is_super_admin
        if is_active is not None and user is not None:
            user.is_active = is_active
        await self.session.commit()
        await self.session.refresh(administrator)
        await self.session.refresh(user)
        return self._administrator_entity(administrator, user)

    async def delete_administrator(self, administrator_id: str) -> None:
        administrator = await self.session.get(AdministratorModel, administrator_id)
        if administrator is None:
            raise AdministratorNotFoundError(administrator_id=administrator_id)
        user = await self.session.get(UserModel, administrator.user_id)
        await self.session.delete(administrator)
        if user is not None:
            await self.session.delete(user)
        await self.session.commit()

    async def _ensure_username_available(self, username: str, error_type):
        result = await self.session.execute(select(UserModel.id).where(UserModel.username == username))
        if result.scalar_one_or_none() is not None:
            raise error_type(username=username)

    @staticmethod
    def _tuple_to_storage(values: tuple[str, ...]) -> str:
        return ",".join(values)

    @staticmethod
    def _tuple_from_storage(values: str) -> tuple[str, ...]:
        return tuple(value for value in values.split(",") if value)

    def _user_entity(self, user: UserModel) -> User:
        return User(id=user.id, username=user.username, roles=self._tuple_from_storage(user.roles), is_active=user.is_active, created_at=user.created_at, updated_at=user.updated_at)

    def _seller_entity(self, seller: SellerModel, user: UserModel) -> Seller:
        return Seller(id=seller.id, user=self._user_entity(user), company_name=seller.company_name, tax_id=seller.tax_id, contact_phone=seller.contact_phone, store_description=seller.store_description, is_verified=seller.is_verified, created_at=seller.created_at, updated_at=seller.updated_at)

    def _buyer_entity(self, buyer: BuyerModel, user: UserModel) -> Buyer:
        return Buyer(id=buyer.id, user=self._user_entity(user), full_name=buyer.full_name, phone=buyer.phone, shipping_address=buyer.shipping_address, created_at=buyer.created_at, updated_at=buyer.updated_at)

    def _administrator_entity(self, administrator: AdministratorModel, user: UserModel) -> Administrator:
        return Administrator(id=administrator.id, user=self._user_entity(user), full_name=administrator.full_name, permissions=self._tuple_from_storage(administrator.permissions), is_super_admin=administrator.is_super_admin, created_at=administrator.created_at, updated_at=administrator.updated_at)
