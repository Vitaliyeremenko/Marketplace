from pydantic import BaseModel, Field


class CreateSellerDto(BaseModel):
    username: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    companyName: str = Field(min_length=2, max_length=255)
    taxId: str | None = Field(default=None, max_length=64)
    contactPhone: str | None = Field(default=None, max_length=64)
    storeDescription: str | None = Field(default=None, max_length=1024)


class UpdateSellerDto(BaseModel):
    companyName: str | None = Field(default=None, min_length=2, max_length=255)
    taxId: str | None = Field(default=None, max_length=64)
    contactPhone: str | None = Field(default=None, max_length=64)
    storeDescription: str | None = Field(default=None, max_length=1024)
    isVerified: bool | None = None
    isActive: bool | None = None


class SellerResponseDto(BaseModel):
    id: str
    userId: str
    username: str
    roles: list[str]
    isActive: bool
    companyName: str
    taxId: str | None
    contactPhone: str | None
    storeDescription: str | None
    isVerified: bool
    createdAt: str
    updatedAt: str


class CreateBuyerDto(BaseModel):
    username: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    fullName: str = Field(min_length=2, max_length=255)
    phone: str | None = Field(default=None, max_length=64)
    shippingAddress: str | None = Field(default=None, max_length=1024)


class UpdateBuyerDto(BaseModel):
    fullName: str | None = Field(default=None, min_length=2, max_length=255)
    phone: str | None = Field(default=None, max_length=64)
    shippingAddress: str | None = Field(default=None, max_length=1024)
    isActive: bool | None = None


class BuyerResponseDto(BaseModel):
    id: str
    userId: str
    username: str
    roles: list[str]
    isActive: bool
    fullName: str
    phone: str | None
    shippingAddress: str | None
    createdAt: str
    updatedAt: str


class CreateAdministratorDto(BaseModel):
    username: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    fullName: str = Field(min_length=2, max_length=255)
    permissions: list[str] = Field(default_factory=list)
    isSuperAdmin: bool = False


class UpdateAdministratorDto(BaseModel):
    fullName: str | None = Field(default=None, min_length=2, max_length=255)
    permissions: list[str] | None = None
    isSuperAdmin: bool | None = None
    isActive: bool | None = None


class AdministratorResponseDto(BaseModel):
    id: str
    userId: str
    username: str
    roles: list[str]
    isActive: bool
    fullName: str
    permissions: list[str]
    isSuperAdmin: bool
    createdAt: str
    updatedAt: str
