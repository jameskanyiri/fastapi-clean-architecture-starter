"""
Country API endpoints

CRUD operations for country management.
"""
from typing import Annotated

from fastapi import Depends, Query, status

from app.core.router.router import get_version_router
from app.features.country.application.country_service import CountryService
from app.features.country.api.schemas import (
    CountryListResponse,
    CountryResponse,
    CreateCountryRequest,
    UpdateCountryRequest,
    PaginationMeta,
)
from app.features.country.api.interface.map_create_country_request_to_country_entity import (
    map_create_country_request_to_country_entity,
)
from app.features.country.api.interface.map_update_country_request_to_country_entity import (
    map_update_country_request_to_country_entity,
)
from app.features.country.api.interface.map_country_entity_to_country_out import (
    map_country_entity_to_country_out,
    map_country_entities_to_country_out_list,
)


v1_router = get_version_router(version="v1")


def get_country_service() -> CountryService:
    """Composition root override hook.

    The API layer declares that it needs a CountryService. `app.main` supplies
    the concrete dependency graph, keeping infrastructure imports out of routes.
    """
    raise RuntimeError("CountryService dependency is not configured")


@v1_router.post("/countries", status_code=status.HTTP_201_CREATED)
def create_country(
    country_data: CreateCountryRequest,
    country_service: Annotated[CountryService, Depends(get_country_service)],
) -> CountryResponse:
    """
    Create a country

    Args:
        country_data: CreateCountryRequest
        country_service: CountryService dependency
    Returns:
        CountryResponse: Success response with country data
    """
    # Map request → entity
    country_entity = map_create_country_request_to_country_entity(country_data)

    # Create the country (exceptions are handled by global exception handlers)
    created_entity = country_service.create_country(country=country_entity)

    # Map entity → response schema
    return CountryResponse(
        status="success",
        data=map_country_entity_to_country_out(created_entity),
        message="Country created successfully",
    )


@v1_router.get("/countries", status_code=status.HTTP_200_OK)
def get_all_countries(
    country_service: Annotated[CountryService, Depends(get_country_service)],
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    limit: Annotated[int, Query(ge=1, le=100, description="Page size")] = 20,
) -> CountryListResponse:
    """
    Get all countries

    Args:
        page: Page number (1-indexed)
        limit: Page size
        country_service: CountryService dependency
    Returns:
        CountryListResponse: Success response with list of countries and pagination meta
    """
    # Get all countries (exceptions are handled by global exception handlers)
    offset = (page - 1) * limit
    country_entities, total, total_pages = country_service.get_all_countries(
        skip=offset,
        limit=limit,
    )

    # Map entities → response schemas
    countries_out = map_country_entities_to_country_out_list(country_entities)

    meta = PaginationMeta(
        total=total,
        total_pages=total_pages,
        current_page=page,
        page_size=limit,
    )

    return CountryListResponse(
        status="success",
        data=countries_out,
        meta=meta,
    )


@v1_router.get("/countries/{country_id}", status_code=status.HTTP_200_OK)
def get_country(
    country_id: int,
    country_service: Annotated[CountryService, Depends(get_country_service)],
) -> CountryResponse:
    """
    Get a country by id

    Args:
        country_id: Country ID
        country_service: CountryService dependency
    Returns:
        CountryResponse: Success response with country data
    """
    # Get the country by id (exceptions are handled by global exception handlers)
    country_entity = country_service.get_country(country_id)

    # Map entity → response schema
    return CountryResponse(
        status="success",
        data=map_country_entity_to_country_out(country_entity),
    )


@v1_router.patch("/countries/{country_id}", status_code=status.HTTP_200_OK)
def update_country(
    country_id: int,
    country_data: UpdateCountryRequest,
    country_service: Annotated[CountryService, Depends(get_country_service)],
) -> CountryResponse:
    """
    Update a country

    Args:
        country_id: Country ID
        country_data: UpdateCountryRequest
        country_service: CountryService dependency
    Returns:
        CountryResponse: Success response with updated country data
    """
    # Map request → entity
    country_entity = map_update_country_request_to_country_entity(country_data)

    # Update the country (exceptions are handled by global exception handlers)
    updated_entity = country_service.update_country(
        country_id=country_id,
        country=country_entity,
    )

    # Map entity → response schema
    return CountryResponse(
        status="success",
        data=map_country_entity_to_country_out(updated_entity),
        message="Country updated successfully",
    )


@v1_router.delete("/countries/{country_id}", status_code=status.HTTP_200_OK)
def delete_country(
    country_id: int,
    country_service: Annotated[CountryService, Depends(get_country_service)],
) -> CountryResponse:
    """
    Delete a country

    Args:
        country_id: Country ID
        country_service: CountryService dependency
    Returns:
        CountryResponse: Success response
    """
    # Delete the country (exceptions are handled by global exception handlers)
    _ = country_service.delete_country(country_id=country_id)

    # Return success response (no data for delete)
    return CountryResponse(
        status="success",
        data=None,
        message="Country deleted successfully",
    )
