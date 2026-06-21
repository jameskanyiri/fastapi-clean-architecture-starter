import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.data.source.local.base import Base
from app.core.exceptions.domain import NotFoundError
from app.core.exceptions.repository import UniqueConstraintFailure
from app.features.country.domain.country_entity import CountryEntity
from app.features.country.infrastructure.models.country_model import CountryModel
from app.features.country.infrastructure.repositories.country_repository import CountryRepository


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine, tables=[CountryModel.__table__])
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()
        Base.metadata.drop_all(bind=engine, tables=[CountryModel.__table__])


def test_repository_creates_gets_lists_updates_and_deletes_country(session):
    repository = CountryRepository(session=session)

    created = repository.create_country(
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
    )
    assert created.id == 1

    assert repository.get_country(created.id).name == "Kenya"

    updated = repository.update_country(
        created.id,
        CountryEntity(name="Republic of Kenya"),
    )
    assert updated.name == "Republic of Kenya"
    assert updated.country_code == "KE"

    countries, total, total_pages = repository.get_all_countries(skip=0, limit=10)
    assert [country.name for country in countries] == ["Republic of Kenya"]
    assert total == 1
    assert total_pages == 1

    assert repository.delete_country(created.id) is True
    with pytest.raises(NotFoundError):
        repository.get_country(created.id)


def test_repository_paginates_by_id_order(session):
    repository = CountryRepository(session=session)
    for entity in [
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
        CountryEntity(name="Uganda", country_code="UG", currency_code="UGX"),
        CountryEntity(name="Tanzania", country_code="TZ", currency_code="TZS"),
    ]:
        repository.create_country(entity)

    countries, total, total_pages = repository.get_all_countries(skip=1, limit=1)

    assert [country.name for country in countries] == ["Uganda"]
    assert total == 3
    assert total_pages == 3


def test_repository_raises_not_found_for_missing_update_and_delete(session):
    repository = CountryRepository(session=session)

    with pytest.raises(NotFoundError):
        repository.update_country(99, CountryEntity(name="Missing"))

    with pytest.raises(NotFoundError):
        repository.delete_country(99)


def test_repository_maps_unique_constraint_failures(session):
    repository = CountryRepository(session=session)
    repository.create_country(
        CountryEntity(name="Kenya", country_code="KE", currency_code="KES"),
    )

    with pytest.raises(UniqueConstraintFailure):
        repository.create_country(
            CountryEntity(name="Kenya", country_code="KEN", currency_code="KES"),
        )

    countries, total, _ = repository.get_all_countries(skip=0, limit=10)
    assert total == 1
    assert countries[0].country_code == "KE"
