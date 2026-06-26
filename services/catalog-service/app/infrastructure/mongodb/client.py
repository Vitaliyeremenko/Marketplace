import os

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase

mongodb_url = os.getenv(
    "MONGODB_URL",
    "mongodb://catalog_user:catalog_password@localhost:27017/catalog_db?authSource=admin",
)
mongodb_database = os.getenv("MONGODB_DATABASE", "catalog_db")

client: AsyncIOMotorClient = AsyncIOMotorClient(mongodb_url)


def get_database() -> AsyncIOMotorDatabase:
    return client[mongodb_database]


def get_products_collection() -> AsyncIOMotorCollection:
    return get_database()["products"]


def close_mongo_client() -> None:
    client.close()
