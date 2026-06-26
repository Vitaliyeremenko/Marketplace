from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.health_routes import router as health_router
from app.api.payment_routes import router as payment_router
from app.infrastructure.postgres.database import create_database_schema, dispose_engine
from app.infrastructure.rabbitmq.rabbitmq_service import close_rabbitmq, start_order_created_consumer


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_database_schema()
    await start_order_created_consumer()
    yield
    await close_rabbitmq()
    await dispose_engine()


app = FastAPI(title="Payment Service", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(payment_router)
