from app.application.product_service import ProductService
from app.infrastructure.mongodb.client import get_products_collection
from app.infrastructure.mongodb.product_repository import MongoProductRepository


def get_product_service() -> ProductService:
    return ProductService(
        repository=MongoProductRepository(collection=get_products_collection())
    )
