from app.features.country.api.schemas import UpdateCountryRequest
from app.features.country.domain.country_entity import CountryEntity

def map_update_country_request_to_country_entity(request: UpdateCountryRequest) -> CountryEntity:
    """
    Maps a UpdateCountryRequest to a CountryEntity

    Args:
        request (UpdateCountryRequest): _description_

    Returns:
        CountryEntity: The mapped country entity
    """
    return CountryEntity(
        name=request.name,
        country_code=request.country_code,
        currency_code=request.currency_code,
    )