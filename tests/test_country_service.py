import pytest

from app.core.exceptions.domain import DuplicateError, NotFoundError
from app.core.exceptions.repository import UniqueConstraintFailure
from app.features.country.application.interface.country_repository_interface import (
    CountryRepositoryInterface,
)
from app.features.country.application.country_service import CountryService
from app.features.country.domain.country_entity import CountryEntity


class FakeCountryRepository(CountryRepositoryInterface):
    def __init__(self, duplicate_on_write: bool = False):
        self.duplicate_on_write = duplicate_on_write
        self.countries: dict[int, CountryEntity] = {}
        self.next_id = 1

    def create_country(self, country: CountryEntity) -> CountryEntity:
        if self.duplicate_on_write:
            raise UniqueConstraintFailure()
        created = CountryEntity(
            id=self.next_id,
            name=country.name,
            country_code=country.country_code,
            currency_code=country.currency_code,
        )
        self.countries[self.next_id] = created
        self.next_id += 1
        return created

    def get_country(self, country_id: int) -> CountryEntity:
        try:
            return self.countries[country_id]
        except KeyError as exc:
            raise NotFoundError("Country", resource_id=country_id) from exc

    def get_all_countries(self, skip: int, limit: int) -> tuple[list[CountryEntity], int, int]:
        countries = list(self.countries.values())
        total = len(countries)
        page = countries[skip : skip + limit]
        return page, total, 1 if total else 0

    def update_country(self, country_id: int, country: CountryEntity) -> CountryEntity:
        if self.duplicate_on_write:
            raise UniqueConstraintFailure()
        current = self.get_country(country_id)
        updated = CountryEntity(
            id=current.id,
            name=country.name or current.name,
            country_code=country.country_code or current.country_code,
            currency_code=country.currency_code or current.currency_code,
        )
        self.countries[country_id] = updated
        return updated

    def delete_country(self, country_id: int) -> bool:
        self.get_country(country_id)
        del self.countries[country_id]
        return True


def test_service_delegates_country_use_cases_to_repository():
    repository = FakeCountryRepository()
    service = CountryService(country_repository=repository)

    created = service.create_country(
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
    )
    assert created.id == 1

    updated = service.update_country(created.id, CountryEntity(name="Republic of Kenya"))
    assert updated.name == "Republic of Kenya"

    countries, total, total_pages = service.get_all_countries(skip=0, limit=10)
    assert countries == [updated]
    assert total == 1
    assert total_pages == 1

    assert service.get_country(created.id) == updated
    assert service.delete_country(created.id) is True


def test_service_translates_repository_uniqueness_failure_on_create():
    service = CountryService(country_repository=FakeCountryRepository(duplicate_on_write=True))

    with pytest.raises(DuplicateError, match="name or code"):
        service.create_country(
            CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
        )


def test_service_translates_repository_uniqueness_failure_on_update():
    repository = FakeCountryRepository()
    created = repository.create_country(
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
    )
    repository.duplicate_on_write = True
    service = CountryService(country_repository=repository)

    with pytest.raises(DuplicateError, match="name or code"):
        service.update_country(created.id, CountryEntity(country_code="UG"))
