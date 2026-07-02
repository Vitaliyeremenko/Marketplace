from app.api.dto.product_dto import CreateProductDto, UpdateProductDto
from app.domain.entities.product import Product
from app.domain.exceptions import ProductNotFoundError
from app.domain.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def list_products(self) -> list[Product]:
        return await self.repository.find_all()

    async def get_product(self, product_id: str) -> Product:
        product = await self.repository.find_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        return product

    async def create_product(self, product: CreateProductDto) -> Product:
        return await self.repository.create(product)

    async def update_product(self, product_id: str, product: UpdateProductDto) -> Product:
        updated_product = await self.repository.update(product_id, product)

        if updated_product is None:
            raise ProductNotFoundError(product_id)

        return updated_product

    async def delete_product(self, product_id: str) -> None:
        deleted = await self.repository.delete(product_id)

        if not deleted:
            raise ProductNotFoundError(product_id)
