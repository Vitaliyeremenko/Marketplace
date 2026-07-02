from typing import Protocol

from app.api.dto.product_dto import CreateProductDto, UpdateProductDto
from app.domain.entities.product import Product


class ProductRepository(Protocol):
    async def find_all(self) -> list[Product]:
        pass

    async def find_by_id(self, product_id: str) -> Product | None:
        pass

    async def create(self, product: CreateProductDto) -> Product:
        pass

    async def update(self, product_id: str, product: UpdateProductDto) -> Product | None:
        pass

    async def delete(self, product_id: str) -> bool:
        pass
