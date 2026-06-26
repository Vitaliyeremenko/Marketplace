from typing import Protocol

from app.domain.entities.product import Product


class ProductRepository(Protocol):
    async def find_all(self) -> list[Product]:
        pass

    async def find_by_id(self, product_id: str) -> Product | None:
        pass
