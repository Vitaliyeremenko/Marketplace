from app.domain.entities.product import Product
from app.domain.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def list_products(self) -> list[Product]:
        return await self.repository.find_all()

    async def get_product(self, product_id: str) -> Product | None:
        return await self.repository.find_by_id(product_id)
