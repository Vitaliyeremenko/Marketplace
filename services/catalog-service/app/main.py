from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.exception_handlers import product_not_found_handler
from app.api.health_routes import router as health_router
from app.api.product_routes import router as product_router
from app.domain.exceptions import ProductNotFoundError
from app.infrastructure.mongodb.client import close_mongo_client
from app.infrastructure.mongodb.seed_products import seed_products


@asynccontextmanager
async def lifespan(app: FastAPI):
    await seed_products()
    yield
    close_mongo_client()


app = FastAPI(title="Catalog Service", version="0.1.0", lifespan=lifespan)
app.add_exception_handler(ProductNotFoundError, product_not_found_handler)
app.include_router(health_router)
app.include_router(product_router)
