from dataclasses import dataclass
from datetime import datetime

from app.domain.entities.user import User


@dataclass(frozen=True)
class Seller:
    id: str
    user: User
    company_name: str
    tax_id: str | None
    contact_phone: str | None
    store_description: str | None
    is_verified: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class Buyer:
    id: str
    user: User
    full_name: str
    phone: str | None
    shipping_address: str | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class Administrator:
    id: str
    user: User
    full_name: str
    permissions: tuple[str, ...]
    is_super_admin: bool
    created_at: datetime
    updated_at: datetime
