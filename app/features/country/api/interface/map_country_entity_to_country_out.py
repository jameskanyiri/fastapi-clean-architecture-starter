"""
Mapper: CountryEntity → CountryOut

Converts domain entity to API response schema.
This ensures the API contract is decoupled from domain internals.
"""
from app.features.country.domain.country_entity import CountryEntity
from app.features.country.api.schemas import CountryOut


def map_country_entity_to_country_out(entity: CountryEntity) -> CountryOut:
    """
    Map a CountryEntity to a CountryOut response schema.
    
    Args:
        entity: CountryEntity from domain/service layer
    Returns:
        CountryOut: API response schema
    Raises:
        ValueError: If required fields are missing
    """
    if entity.id is None:
        raise ValueError("Country ID is required for response")
    if entity.name is None:
        raise ValueError("Country name is required for response")
    if entity.country_code is None:
        raise ValueError("Country code is required for response")
    if entity.currency_code is None:
        raise ValueError("Currency code is required for response")
    
    return CountryOut(
        id=entity.id,
        name=entity.name,
        country_code=entity.country_code,
        currency_code=entity.currency_code,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )


def map_country_entities_to_country_out_list(entities: list[CountryEntity]) -> list[CountryOut]:
    """
    Map a list of CountryEntities to CountryOut response schemas.
    
    Args:
        entities: List of CountryEntity from domain/service layer
    Returns:
        list[CountryOut]: List of API response schemas
    """
    return [map_country_entity_to_country_out(entity) for entity in entities]

