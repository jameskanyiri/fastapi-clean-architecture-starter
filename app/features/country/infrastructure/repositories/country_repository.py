import math
from typing import override

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.exceptions.domain import DomainException, NotFoundError
from app.core.exceptions.repository import (
    ConnectionFailure,
    RepositoryException,
    TransactionFailure,
    UniqueConstraintFailure,
)
from app.features.country.application.interface.country_repository_interface import (
    CountryRepositoryInterface,
)
from app.features.country.domain.country_entity import CountryEntity
from app.features.country.infrastructure.mappers.map_country_entity_to_country_model import (
    map_country_entity_to_country_model,
)
from app.features.country.infrastructure.mappers.map_country_model_to_country_entity import (
    map_country_model_to_country_entity,
)
from app.features.country.infrastructure.models.country_model import CountryModel


class CountryRepository(CountryRepositoryInterface):
    """
    Repository for the country

    Args:
        CountryRepositoryInterface: Interface for the country repository
    """

    def __init__(self, session: Session):
        super().__init__()
        self.session: Session = session

    @override
    def create_country(self, country: CountryEntity) -> CountryEntity:
        """
        Create a country

        Args:
            country: CountryEntity
        Returns:
            CountryEntity: The created country
        """

        try:
            # Map the country entity to a country model
            country_model = map_country_entity_to_country_model(country)

            # Add the country model to the session
            self.session.add(country_model)

            # Commit the session
            self.session.commit()
            self.session.refresh(country_model)

            # Map the country model to a country entity and return it
            return map_country_model_to_country_entity(country_model)

        except DomainException:
            # Re-raise domain exceptions (they should bubble up to global handlers)
            raise
        except IntegrityError as e:
            self.session.rollback()
            raise UniqueConstraintFailure() from e
        except OperationalError as e:
            self.session.rollback()
            raise ConnectionFailure() from e
        except SQLAlchemyError as e:
            self.session.rollback()
            raise TransactionFailure() from e
        except Exception as e:
            self.session.rollback()
            raise RepositoryException() from e

    @override
    def get_country(self, country_id: int) -> CountryEntity:
        """
        Get a country by id

        Args:
            country_id: int
        Returns:
            CountryEntity: The country
        """
        try:
            # Find if the country exists
            result = (
                self.session.query(CountryModel)
                .filter(CountryModel.id == country_id)
                .first()
            )

            # Raise an error if the country does not exist
            if result is None:
                raise NotFoundError("Country", resource_id=country_id)

            # Map the country model to a country entity and return it
            return map_country_model_to_country_entity(result)

        except DomainException:
            # Re-raise domain exceptions (they should bubble up to global handlers)
            raise
        except OperationalError as e:
            raise ConnectionFailure() from e
        except SQLAlchemyError as e:
            raise TransactionFailure() from e
        except Exception as e:
            raise RepositoryException() from e

    @override
    def get_all_countries(
        self, skip: int, limit: int
    ) -> tuple[list[CountryEntity], int, int]:
        """
        Get all countries

        Args:
            skip: int
            limit: int
        Returns:
            tuple[list[CountryEntity], int, int]: A tuple containing the list of all countries, the total number of countries, and the total number of pages
        """

        try:
            # Find all countries
            countries = (
                self.session.query(CountryModel)
                .order_by(CountryModel.id)
                .offset(skip)
                .limit(limit)
                .all()
            )

            # Get the total number of countries
            total = self.session.query(func.count(CountryModel.id)).scalar() or 0

            # Calculate the total number of pages
            total_pages = math.ceil(total / limit) if limit > 0 else 1

            # Map the country models to country entities and return them
            result = [
                map_country_model_to_country_entity(country) for country in countries
            ]

            return result, total, total_pages
        except DomainException:
            # Re-raise domain exceptions (they should bubble up to global handlers)
            raise
        except OperationalError as e:
            raise ConnectionFailure() from e
        except SQLAlchemyError as e:
            raise TransactionFailure() from e
        except Exception as e:
            raise RepositoryException() from e

    @override
    def update_country(self, country_id: int, country: CountryEntity) -> CountryEntity:
        """
        Update a country

        Args:
            country_id: int
            country: CountryEntity
        Returns:
            CountryEntity: The updated country
        """

        try:

            # Find if the country exists
            country_model = (
                self.session.query(CountryModel)
                .filter(CountryModel.id == country_id)
                .first()
            )

            # Raise an error if the country does not exist
            if country_model is None:
                raise NotFoundError("Country", resource_id=country_id)

            # Map country entity to country model
            country_model = map_country_entity_to_country_model(country, country_model)

            # Commit the session
            self.session.commit()

            # Refresh to get updated values
            self.session.refresh(country_model)

            # Map the country model to a country entity and return it
            return map_country_model_to_country_entity(country_model)

        except DomainException:
            # Re-raise domain exceptions (they should bubble up to global handlers)
            raise
        except IntegrityError as e:
            self.session.rollback()
            raise UniqueConstraintFailure() from e
        except OperationalError as e:
            self.session.rollback()
            raise ConnectionFailure() from e
        except SQLAlchemyError as e:
            self.session.rollback()
            raise TransactionFailure() from e
        except Exception as e:
            self.session.rollback()
            raise RepositoryException() from e

    @override
    def delete_country(self, country_id: int) -> bool:
        """
        Delete a country

        Args:
            country_id: int
        Returns:
            bool: True if the country was deleted, False otherwise
        """

        try:
            # Find if the country exists
            country_model = (
                self.session.query(CountryModel)
                .filter(CountryModel.id == country_id)
                .first()
            )

            # Raise an error if the country does not exist
            if country_model is None:
                raise NotFoundError("Country", resource_id=country_id)

            # Delete the country model from the session
            self.session.delete(country_model)

            # Commit the session
            self.session.commit()

            # Return True if the country was deleted, False otherwise
            return True

        except DomainException:
            # Re-raise domain exceptions (they should bubble up to global handlers)
            raise
        except OperationalError as e:
            self.session.rollback()
            raise ConnectionFailure() from e
        except SQLAlchemyError as e:
            self.session.rollback()
            raise TransactionFailure() from e
        except Exception as e:
            self.session.rollback()
            raise RepositoryException() from e
