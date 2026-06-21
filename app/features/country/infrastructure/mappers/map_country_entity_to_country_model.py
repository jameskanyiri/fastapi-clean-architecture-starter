from typing import Optional

from sqlalchemy.inspection import inspect
from sqlalchemy.orm import Mapper

from app.features.country.domain.country_entity import CountryEntity
from app.features.country.infrastructure.models.country_model import CountryModel


def map_country_entity_to_country_model(
    entity: CountryEntity,
    model: Optional[CountryModel] = None,
) -> CountryModel:
    """Map a CountryEntity to a CountryModel."""
    if model is None:
        return CountryModel(
            id=entity.id,
            name=entity.name,
            country_code=entity.country_code,
            currency_code=entity.currency_code,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    mapper: Mapper[CountryModel] = inspect(CountryModel)

    column_names = [col.key for col in mapper.column_attrs]
    primary_keys = [col.key for col in mapper.primary_key]
    skip = primary_keys + ["created_at", "updated_at"]

    for column in column_names:
        if column in skip:
            continue

        if hasattr(entity, column):
            value = getattr(entity, column)

            if value is not None:
                setattr(model, column, value)

    return model
