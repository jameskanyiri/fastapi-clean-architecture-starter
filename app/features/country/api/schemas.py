"""
Country API schemas

Request and response models for country endpoints.
Separates API contract from domain entities.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# =============================================================================
# Response Schemas (API contract - decoupled from domain entities)
# =============================================================================

class CountryOut(BaseModel):
    """Country data for API responses"""

    id: int
    name: str
    country_code: str
    currency_code: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# =============================================================================
# Request Schemas
# =============================================================================

class CreateCountryRequest(BaseModel):
    name: str = Field(..., description="The name of the country")
    country_code: str = Field(..., description="The country code of the country")
    currency_code: str = Field(..., description="The currency code of the country")


class UpdateCountryRequest(BaseModel):
    name: Optional[str] = Field(None, description="The name of the country")
    country_code: Optional[str] = Field(None, description="The country code of the country")
    currency_code: Optional[str] = Field(None, description="The currency code of the country")


# =============================================================================
# Pagination
# =============================================================================

class PaginationMeta(BaseModel):
    total: int = Field(..., description="The total number of countries")
    total_pages: int = Field(..., description="The total number of pages")
    current_page: int = Field(..., description="The current page number")
    page_size: int = Field(..., description="The number of countries per page")


# =============================================================================
# Response Wrappers
# =============================================================================

class CountryResponse(BaseModel):
    """Single country response"""

    status: str
    data: Optional[CountryOut] = None
    message: Optional[str] = None


class CountryListResponse(BaseModel):
    """List of countries response"""

    status: str
    data: list[CountryOut]
    meta: PaginationMeta = Field(..., description="The pagination meta data")
    message: Optional[str] = None
