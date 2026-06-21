from app.features.country.infrastructure.repositories.country_repository import CountryRepository
from app.features.country.application.interface.country_repository_interface import CountryRepositoryInterface
from app.features.country.application.country_service import CountryService
from app.core.providers.db import get_db_session
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi import Depends

def get_country_repository(db_session: Annotated[Session, Depends(get_db_session)]) -> CountryRepositoryInterface:
    """
    Get the country repository

    Args:
        db_session: Session
    Returns:
        CountryRepositoryInterface: The country repository
    """
    return CountryRepository(session=db_session)


def get_country_service(country_repository: Annotated[CountryRepositoryInterface, Depends(get_country_repository)]) -> CountryService:
    """
    Get the country service

    Args:
        country_repository: CountryRepositoryInterface
    Returns:
        CountryService: The country service
    """
    return CountryService(country_repository=country_repository)