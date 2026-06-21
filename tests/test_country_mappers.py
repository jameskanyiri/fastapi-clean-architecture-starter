import pytest

from app.features.country.api.interface.map_country_entity_to_country_out import (
    map_country_entity_to_country_out,
)
from app.features.country.api.interface.map_create_country_request_to_country_entity import (
    map_create_country_request_to_country_entity,
)
from app.features.country.api.interface.map_update_country_request_to_country_entity import (
    map_update_country_request_to_country_entity,
)
from app.features.country.api.schemas import CreateCountryRequest, UpdateCountryRequest
from app.features.country.domain.country_entity import CountryEntity
from app.features.country.infrastructure.mappers.map_country_entity_to_country_model import (
    map_country_entity_to_country_model,
)
from app.features.country.infrastructure.mappers.map_country_model_to_country_entity import (
    map_country_model_to_country_entity,
)
from app.features.country.infrastructure.models.country_model import CountryModel


def test_create_request_maps_to_domain_entity_with_normalized_codes():
    request = CreateCountryRequest(
        name=" Kenya ",
        country_code="ke",
        currency_code="kes",
    )

    entity = map_create_country_request_to_country_entity(request)

    assert entity == CountryEntity(
        name="Kenya",
        country_code="KE",
        currency_code="KES",
    )


def test_update_request_maps_only_supplied_domain_values():
    request = UpdateCountryRequest(name="Republic of Kenya")

    entity = map_update_country_request_to_country_entity(request)

    assert entity.name == "Republic of Kenya"
    assert entity.country_code is None
    assert entity.currency_code is None


def test_domain_entity_maps_to_api_response():
    entity = CountryEntity(
        id=7,
        name="Kenya",
        country_code="KE",
        currency_code="KES",
    )

    response = map_country_entity_to_country_out(entity)

    assert response.id == 7
    assert response.name == "Kenya"
    assert response.country_code == "KE"
    assert response.currency_code == "KES"


def test_api_response_mapper_rejects_incomplete_entity():
    with pytest.raises(ValueError, match="Country ID is required"):
        map_country_entity_to_country_out(
            CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
        )


def test_domain_entity_maps_to_new_and_existing_models():
    model = map_country_entity_to_country_model(
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
    )
    assert isinstance(model, CountryModel)
    assert model.name == "Kenya"

    updated = map_country_entity_to_country_model(
        CountryEntity(name="Republic of Kenya"),
        model=model,
    )
    assert updated is model
    assert updated.name == "Republic of Kenya"
    assert updated.country_code == "KE"
    assert updated.currency_code == "KES"


def test_model_maps_to_domain_entity():
    model = CountryModel(
        id=3,
        name="Kenya",
        country_code="KE",
        currency_code="KES",
    )

    entity = map_country_model_to_country_entity(model)

    assert entity == CountryEntity(
        id=3,
        name="Kenya",
        country_code="KE",
        currency_code="KES",
    )
