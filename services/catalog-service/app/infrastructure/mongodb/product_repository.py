from typing import Any

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorCollection

from app.api.dto.product_dto import CreateProductDto, UpdateProductDto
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
        try:
            object_id = ObjectId(product_id)
        except InvalidId:
            return None

        document = await self.collection.find_one({"_id": object_id})

        if document is None:
            return None

        return self._to_domain(document)

    async def create(self, product: CreateProductDto) -> Product:
        document = product.model_dump()
        result = await self.collection.insert_one(document)
        return Product(
            id=str(result.inserted_id),
            **document,
        )

    async def update(self, product_id: str, product: UpdateProductDto) -> Product | None:
        try:
            object_id = ObjectId(product_id)
        except InvalidId:
            return None

        document = product.model_dump()
        result = await self.collection.update_one({"_id": object_id}, {"$set": document})

        if result.matched_count == 0:
            return None

        return Product(
            id=product_id,
            **document,
        )

    async def delete(self, product_id: str) -> bool:
        try:
            object_id = ObjectId(product_id)
        except InvalidId:
            return False

        result = await self.collection.delete_one({"_id": object_id})
        return result.deleted_count > 0

    def _to_domain(self, document: dict[str, Any]) -> Product:
        return Product(
            id=str(document["_id"]),
            name=document["name"],
            price=document["price"],
            currency=document["currency"],
            in_stock=document["in_stock"],
        )
