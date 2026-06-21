from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.data.source.local.init_db import create_tables
from app.core.http_errors import register_exception_handlers
from app.core.providers.env_config import get_env_config
from app.features.country import v1_country_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = get_env_config()
    if config.auto_create_tables:
        create_tables()
    yield


config = get_env_config()

app = FastAPI(
    title=config.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(v1_country_router)

register_exception_handlers(app)
