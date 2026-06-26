from typing import Any

from motor.motor_asyncio import AsyncIOMotorCollection

from app.domain.entities.product import Product
from app.domain.repositories.product_repository import ProductRepository


class MongoProductRepository(ProductRepository):
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def find_all(self) -> list[Product]:
        cursor = self.collection.find({}).sort("name", 1)
        documents = await cursor.to_list(length=None)
        return [self._to_domain(document) for document in documents]

    async def find_by_id(self, product_id: str) -> Product | None:
        document = await self.collection.find_one({"_id": product_id})

        if document is None:
            return None

        return self._to_domain(document)

    def _to_domain(self, document: dict[str, Any]) -> Product:
        return Product(
            id=document["_id"],
            name=document["name"],
            price=document["price"],
            currency=document["currency"],
            in_stock=document["in_stock"],
        )
