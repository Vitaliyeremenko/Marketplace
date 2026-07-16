from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dto.account_profile_dto import (
    AdministratorResponseDto,
    BuyerResponseDto,
    CreateAdministratorDto,
    CreateBuyerDto,
    CreateSellerDto,
    SellerResponseDto,
    UpdateAdministratorDto,
    UpdateBuyerDto,
    UpdateSellerDto,
)
from app.application.password_service import PasswordService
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
from app.domain.repositories.account_profile_repository import AccountProfileRepository
from app.infrastructure.postgres.models import AdministratorModel, BuyerModel, SellerModel, UserModel


class SellerService:
    def __init__(
        self,
        session: AsyncSession,
        repository: AccountProfileRepository,
        password_service: PasswordService | None = None,
    ):
        self.session = session
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_seller(self, payload: CreateSellerDto) -> SellerResponseDto:
        existing = await self.repository.get_user_by_username(
            session=self.session,
            username=payload.username,
        )

        if existing is not None:
            raise SellerAlreadyExistsError(username=payload.username)

        user, seller = await self.repository.create_seller(
            session=self.session,
            user_id=User.new_id(),
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=("seller",),
            company_name=payload.companyName,
            tax_id=payload.taxId,
            contact_phone=payload.contactPhone,
            store_description=payload.storeDescription,
        )
        entity = await self._save_seller(user, seller)
        return self.to_response(entity)

    async def list_sellers(self) -> list[SellerResponseDto]:
        sellers = await self.repository.list_sellers(self.session)
        return [self.to_response(seller) for seller in sellers]

    async def get_seller(self, seller_id: str) -> SellerResponseDto:
        seller = await self.repository.get_seller(self.session, seller_id)
        if seller is None:
            raise SellerNotFoundError(seller_id=seller_id)
        return self.to_response(seller)

    async def update_seller(
        self,
        seller_id: str,
        payload: UpdateSellerDto,
    ) -> SellerResponseDto:
        user, seller = await self.repository.update_seller(
            session=self.session,
            seller_id=seller_id,
            company_name=payload.companyName,
            tax_id=payload.taxId,
            contact_phone=payload.contactPhone,
            store_description=payload.storeDescription,
            is_verified=payload.isVerified,
            is_active=payload.isActive,
        )

        if user is None or seller is None:
            raise SellerNotFoundError(seller_id=seller_id)

        entity = await self._save_seller(user, seller)
        return self.to_response(entity)

    async def delete_seller(self, seller_id: str) -> None:
        deleted = await self.repository.delete_seller(self.session, seller_id)
        if not deleted:
            raise SellerNotFoundError(seller_id=seller_id)
        await self.session.commit()

    async def _save_seller(self, user: UserModel, seller: SellerModel) -> Seller:
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(seller)
        return self.repository.to_seller_entity(seller, user)

    def to_response(self, seller: Seller) -> SellerResponseDto:
        return SellerResponseDto(
            id=seller.id,
            userId=seller.user.id,
            username=seller.user.username,
            roles=list(seller.user.roles),
            isActive=seller.user.is_active,
            companyName=seller.company_name,
            taxId=seller.tax_id,
            contactPhone=seller.contact_phone,
            storeDescription=seller.store_description,
            isVerified=seller.is_verified,
            createdAt=seller.created_at.isoformat(),
            updatedAt=seller.updated_at.isoformat(),
        )


class BuyerService:
    def __init__(
        self,
        session: AsyncSession,
        repository: AccountProfileRepository,
        password_service: PasswordService | None = None,
    ):
        self.session = session
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_buyer(self, payload: CreateBuyerDto) -> BuyerResponseDto:
        existing = await self.repository.get_user_by_username(
            session=self.session,
            username=payload.username,
        )

        if existing is not None:
            raise BuyerAlreadyExistsError(username=payload.username)

        user, buyer = await self.repository.create_buyer(
            session=self.session,
            user_id=User.new_id(),
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=("buyer",),
            full_name=payload.fullName,
            phone=payload.phone,
            shipping_address=payload.shippingAddress,
        )

        entity = await self._save_buyer(user, buyer)
        return self.to_response(entity)

    async def list_buyers(self) -> list[BuyerResponseDto]:
        buyers = await self.repository.list_buyers(self.session)
        return [self.to_response(buyer) for buyer in buyers]

    async def get_buyer(self, buyer_id: str) -> BuyerResponseDto:
        buyer = await self.repository.get_buyer(self.session, buyer_id)
        if buyer is None:
            raise BuyerNotFoundError(buyer_id=buyer_id)
        return self.to_response(buyer)

    async def update_buyer(
        self,
        buyer_id: str,
        payload: UpdateBuyerDto,
    ) -> BuyerResponseDto:
        user, buyer = await self.repository.update_buyer(
            session=self.session,
            buyer_id=buyer_id,
            full_name=payload.fullName,
            phone=payload.phone,
            shipping_address=payload.shippingAddress,
            is_active=payload.isActive,
        )

        if user is None or buyer is None:
            raise BuyerNotFoundError(buyer_id=buyer_id)

        entity = await self._save_buyer(user, buyer)
        return self.to_response(entity)

    async def delete_buyer(self, buyer_id: str) -> None:
        deleted = await self.repository.delete_buyer(self.session, buyer_id)
        if not deleted:
            raise BuyerNotFoundError(buyer_id=buyer_id)
        await self.session.commit()

    async def _save_buyer(self, user: UserModel, buyer: BuyerModel) -> Buyer:
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(buyer)
        return self.repository.to_buyer_entity(buyer, user)

    def to_response(self, buyer: Buyer) -> BuyerResponseDto:
        return BuyerResponseDto(
            id=buyer.id,
            userId=buyer.user.id,
            username=buyer.user.username,
            roles=list(buyer.user.roles),
            isActive=buyer.user.is_active,
            fullName=buyer.full_name,
            phone=buyer.phone,
            shippingAddress=buyer.shipping_address,
            createdAt=buyer.created_at.isoformat(),
            updatedAt=buyer.updated_at.isoformat(),
        )


class AdministratorService:
    def __init__(
        self,
        session: AsyncSession,
        repository: AccountProfileRepository,
        password_service: PasswordService | None = None,
    ):
        self.session = session
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_administrator(
        self,
        payload: CreateAdministratorDto,
    ) -> AdministratorResponseDto:
        existing = await self.repository.get_user_by_username(
            session=self.session,
            username=payload.username,
        )

        if existing is not None:
            raise AdministratorAlreadyExistsError(username=payload.username)

        user, administrator = await self.repository.create_administrator(
            session=self.session,
            user_id=User.new_id(),
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=("administrator",),
            full_name=payload.fullName,
            permissions=tuple(payload.permissions),
            is_super_admin=payload.isSuperAdmin,
        )

        entity = await self._save_administrator(user, administrator)
        return self.to_response(entity)

    async def list_administrators(self) -> list[AdministratorResponseDto]:
        administrators = await self.repository.list_administrators(self.session)
        return [self.to_response(administrator) for administrator in administrators]

    async def get_administrator(
        self,
        administrator_id: str,
    ) -> AdministratorResponseDto:
        administrator = await self.repository.get_administrator(
            self.session,
            administrator_id,
        )
        if administrator is None:
            raise AdministratorNotFoundError(administrator_id=administrator_id)
        return self.to_response(administrator)

    async def update_administrator(
        self,
        administrator_id: str,
        payload: UpdateAdministratorDto,
    ) -> AdministratorResponseDto:
        user, administrator = await self.repository.update_administrator(
            session=self.session,
            administrator_id=administrator_id,
            full_name=payload.fullName,
            permissions=tuple(payload.permissions) if payload.permissions is not None else None,
            is_super_admin=payload.isSuperAdmin,
            is_active=payload.isActive,
        )

        if user is None or administrator is None:
            raise AdministratorNotFoundError(administrator_id=administrator_id)

        entity = await self._save_administrator(user, administrator)
        return self.to_response(entity)

    async def delete_administrator(self, administrator_id: str) -> None:
        deleted = await self.repository.delete_administrator(
            self.session,
            administrator_id,
        )
        if not deleted:
            raise AdministratorNotFoundError(administrator_id=administrator_id)
        await self.session.commit()

    async def _save_administrator(
        self,
        user: UserModel,
        administrator: AdministratorModel,
    ) -> Administrator:
        await self.session.commit()
        await self.session.refresh(user)
        await self.session.refresh(administrator)
        return self.repository.to_administrator_entity(administrator, user)

    def to_response(self, administrator: Administrator) -> AdministratorResponseDto:
        return AdministratorResponseDto(
            id=administrator.id,
            userId=administrator.user.id,
            username=administrator.user.username,
            roles=list(administrator.user.roles),
            isActive=administrator.user.is_active,
            fullName=administrator.full_name,
            permissions=list(administrator.permissions),
            isSuperAdmin=administrator.is_super_admin,
            createdAt=administrator.created_at.isoformat(),
            updatedAt=administrator.updated_at.isoformat(),
        )
