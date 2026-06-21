from app.features.country.api.schemas import CreateCountryRequest
from app.features.country.domain.country_entity import CountryEntity

def map_create_country_request_to_country_entity(request: CreateCountryRequest) -> CountryEntity:
    """
    Maps a CreateCountryRequest to a CountryEntity

    Args:
        request (CreateCountryRequest): The create country request

    Returns:
        CountryEntity: The mapped country entity
    """
    return CountryEntity(
        name=request.name,
        country_code=request.country_code,
        currency_code=request.currency_code,
    )

