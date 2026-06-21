from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.data.source.local.init_db import create_tables
from app.core.http_errors import register_exception_handlers
from app.core.providers.db import get_db_session
from app.core.providers.env_config import get_env_config
from app.features.country.api import api as country_api
from app.features.country.application.country_service import CountryService
from app.features.country.application.interface.country_repository_interface import (
    CountryRepositoryInterface,
)
from app.features.country.infrastructure.repositories.country_repository import (
    CountryRepository,
)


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


def build_country_repository(
    db_session: Annotated[Session, Depends(get_db_session)],
) -> CountryRepositoryInterface:
    return CountryRepository(session=db_session)


def build_country_service(
    country_repository: Annotated[
        CountryRepositoryInterface,
        Depends(build_country_repository),
    ],
) -> CountryService:
    return CountryService(country_repository=country_repository)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.dependency_overrides[country_api.get_country_service] = build_country_service
app.include_router(country_api.v1_router)

register_exception_handlers(app)
