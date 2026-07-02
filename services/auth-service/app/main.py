from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth_routes import router as auth_router
from app.api.health_routes import router as health_router
from app.api.user_routes import router as user_router
from app.infrastructure.postgres.database import create_database_schema, dispose_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_database_schema()
    yield
    await dispose_engine()


app = FastAPI(title="Auth Service", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(user_router)
