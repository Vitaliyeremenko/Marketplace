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
from app.domain.exceptions import AdministratorNotFoundError, BuyerNotFoundError, SellerNotFoundError
from app.domain.repositories.account_profile_repository import AccountProfileRepository


class SellerService:
    def __init__(self, repository: AccountProfileRepository, password_service: PasswordService | None = None):
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_seller(self, payload: CreateSellerDto) -> SellerResponseDto:
        user_id = User.new_id()
        roles = ("seller",)
        seller = await self.repository.create_seller(
            user_id=user_id,
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=roles,
            company_name=payload.companyName,
            tax_id=payload.taxId,
            contact_phone=payload.contactPhone,
            store_description=payload.storeDescription,
        )
        return self.to_response(seller)

    async def list_sellers(self) -> list[SellerResponseDto]:
        return [self.to_response(seller) for seller in await self.repository.list_sellers()]

    async def get_seller(self, seller_id: str) -> SellerResponseDto:
        seller = await self.repository.get_seller(seller_id)
        if seller is None:
            raise SellerNotFoundError(seller_id=seller_id)
        return self.to_response(seller)

    async def update_seller(self, seller_id: str, payload: UpdateSellerDto) -> SellerResponseDto:
        seller = await self.repository.update_seller(
            seller_id=seller_id,
            company_name=payload.companyName,
            tax_id=payload.taxId,
            contact_phone=payload.contactPhone,
            store_description=payload.storeDescription,
            is_verified=payload.isVerified,
            is_active=payload.isActive,
        )
        return self.to_response(seller)

    async def delete_seller(self, seller_id: str) -> None:
        await self.repository.delete_seller(seller_id)

    def to_response(self, seller: Seller) -> SellerResponseDto:
        return SellerResponseDto(id=seller.id, userId=seller.user.id, username=seller.user.username, roles=list(seller.user.roles), isActive=seller.user.is_active, companyName=seller.company_name, taxId=seller.tax_id, contactPhone=seller.contact_phone, storeDescription=seller.store_description, isVerified=seller.is_verified, createdAt=seller.created_at.isoformat(), updatedAt=seller.updated_at.isoformat())


class BuyerService:
    def __init__(self, repository: AccountProfileRepository, password_service: PasswordService | None = None):
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_buyer(self, payload: CreateBuyerDto) -> BuyerResponseDto:
        user_id = User.new_id()
        roles = ("buyer",)
        buyer = await self.repository.create_buyer(
            user_id=user_id,
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=roles,
            full_name=payload.fullName,
            phone=payload.phone,
            shipping_address=payload.shippingAddress,
        )
        return self.to_response(buyer)

    async def list_buyers(self) -> list[BuyerResponseDto]:
        return [self.to_response(buyer) for buyer in await self.repository.list_buyers()]

    async def get_buyer(self, buyer_id: str) -> BuyerResponseDto:
        buyer = await self.repository.get_buyer(buyer_id)
        if buyer is None:
            raise BuyerNotFoundError(buyer_id=buyer_id)
        return self.to_response(buyer)

    async def update_buyer(self, buyer_id: str, payload: UpdateBuyerDto) -> BuyerResponseDto:
        buyer = await self.repository.update_buyer(
            buyer_id=buyer_id,
            full_name=payload.fullName,
            phone=payload.phone,
            shipping_address=payload.shippingAddress,
            is_active=payload.isActive,
        )
        return self.to_response(buyer)

    async def delete_buyer(self, buyer_id: str) -> None:
        await self.repository.delete_buyer(buyer_id)

    def to_response(self, buyer: Buyer) -> BuyerResponseDto:
        return BuyerResponseDto(id=buyer.id, userId=buyer.user.id, username=buyer.user.username, roles=list(buyer.user.roles), isActive=buyer.user.is_active, fullName=buyer.full_name, phone=buyer.phone, shippingAddress=buyer.shipping_address, createdAt=buyer.created_at.isoformat(), updatedAt=buyer.updated_at.isoformat())


class AdministratorService:
    def __init__(self, repository: AccountProfileRepository, password_service: PasswordService | None = None):
        self.repository = repository
        self.password_service = password_service or PasswordService()

    async def create_administrator(self, payload: CreateAdministratorDto) -> AdministratorResponseDto:
        user_id = User.new_id()
        roles = ("administrator",)
        administrator = await self.repository.create_administrator(
            user_id=user_id,
            username=payload.username,
            password_hash=self.password_service.hash_password(payload.password),
            roles=roles,
            full_name=payload.fullName,
            permissions=tuple(payload.permissions),
            is_super_admin=payload.isSuperAdmin,
        )
        return self.to_response(administrator)

    async def list_administrators(self) -> list[AdministratorResponseDto]:
        return [self.to_response(administrator) for administrator in await self.repository.list_administrators()]

    async def get_administrator(self, administrator_id: str) -> AdministratorResponseDto:
        administrator = await self.repository.get_administrator(administrator_id)
        if administrator is None:
            raise AdministratorNotFoundError(administrator_id=administrator_id)
        return self.to_response(administrator)

    async def update_administrator(self, administrator_id: str, payload: UpdateAdministratorDto) -> AdministratorResponseDto:
        administrator = await self.repository.update_administrator(
            administrator_id=administrator_id,
            full_name=payload.fullName,
            permissions=tuple(payload.permissions) if payload.permissions is not None else None,
            is_super_admin=payload.isSuperAdmin,
            is_active=payload.isActive,
        )
        return self.to_response(administrator)

    async def delete_administrator(self, administrator_id: str) -> None:
        await self.repository.delete_administrator(administrator_id)

    def to_response(self, administrator: Administrator) -> AdministratorResponseDto:
        return AdministratorResponseDto(id=administrator.id, userId=administrator.user.id, username=administrator.user.username, roles=list(administrator.user.roles), isActive=administrator.user.is_active, fullName=administrator.full_name, permissions=list(administrator.permissions), isSuperAdmin=administrator.is_super_admin, createdAt=administrator.created_at.isoformat(), updatedAt=administrator.updated_at.isoformat())
