"""
Country API schemas

Request and response models for country endpoints.
Separates API contract from domain entities.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=100, description="The country name")
    country_code: str = Field(
        ...,
        min_length=2,
        max_length=3,
        description="The ISO country code",
    )
    currency_code: str = Field(
        ...,
        min_length=3,
        max_length=3,
        description="The ISO currency code",
    )

    @field_validator("country_code", "currency_code")
    @classmethod
    def uppercase_codes(cls, value: str) -> str:
        return value.upper()


class UpdateCountryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="The country name")
    country_code: Optional[str] = Field(
        None,
        min_length=2,
        max_length=3,
        description="The ISO country code",
    )
    currency_code: Optional[str] = Field(
        None,
        min_length=3,
        max_length=3,
        description="The ISO currency code",
    )

    @field_validator("country_code", "currency_code")
    @classmethod
    def uppercase_codes(cls, value: str | None) -> str | None:
        return value.upper() if value is not None else value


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
