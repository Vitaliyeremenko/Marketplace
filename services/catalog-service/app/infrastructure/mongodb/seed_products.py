from app.api.dto.product_dto import CreateProductDto
from app.infrastructure.mongodb.client import get_products_collection

DEFAULT_PRODUCTS = [
    CreateProductDto(
        name="Mechanical Keyboard",
        price=129.99,
        currency="USD",
        in_stock=20,
    ),
    CreateProductDto(
        name="Wireless Mouse",
        price=49.99,
        currency="USD",
        in_stock=35,
    ),
    CreateProductDto(
        name="USB-C Dock",
        price=89.5,
        currency="USD",
        in_stock=12,
    ),
]


async def seed_products() -> None:
    collection = get_products_collection()
    existing_count = await collection.count_documents({})

    if existing_count > 0:
        return

    await collection.insert_many(
        [
            product.model_dump()
            for product in DEFAULT_PRODUCTS
        ]
    )
    await collection.create_index("name")
