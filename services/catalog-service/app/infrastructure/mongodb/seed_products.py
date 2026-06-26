from app.domain.entities.product import Product
from app.infrastructure.mongodb.client import get_products_collection

DEFAULT_PRODUCTS = [
    Product(
        id="product-1",
        name="Mechanical Keyboard",
        price=129.99,
        currency="USD",
        in_stock=20,
    ),
    Product(
        id="product-2",
        name="Wireless Mouse",
        price=49.99,
        currency="USD",
        in_stock=35,
    ),
    Product(
        id="product-3",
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
            {
                "_id": product.id,
                "name": product.name,
                "price": product.price,
                "currency": product.currency,
                "in_stock": product.in_stock,
            }
            for product in DEFAULT_PRODUCTS
        ]
    )
    await collection.create_index("name")
