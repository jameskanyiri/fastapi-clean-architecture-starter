from app.core.exceptions.domain import DuplicateError
from app.core.exceptions.repository import UniqueConstraintFailure
from app.features.country.application.interface.country_repository_interface import (
    CountryRepositoryInterface,
)
from app.features.country.domain.country_entity import CountryEntity


class CountryService:
    """Application service for country use cases."""

    def __init__(self, country_repository: CountryRepositoryInterface):
        self.country_repository = country_repository

    def create_country(self, country: CountryEntity) -> CountryEntity:
        """
        Create a country

        Args:
            country: CountryEntity
        Returns:
            CountryEntity: The created country
        Raises:
            CountryAlreadyExistsError: If a country with the same name or code already exists
        """
        try:
            return self.country_repository.create_country(country)
        except UniqueConstraintFailure:
            raise DuplicateError(
                "A country with this name or code already exists",
                resource_type="COUNTRY",
            )

    def get_country(self, country_id: int) -> CountryEntity:
        """
        Get a country by id

        Args:
            country_id: int
        Returns:
            CountryEntity: The country
        """
        return self.country_repository.get_country(country_id)


    def get_all_countries(
        self,
        skip: int,
        limit: int,
    ) -> tuple[list[CountryEntity], int, int]:
        """
        Get all countries

        Args:
            None
        Returns:
            tuple[list[CountryEntity], int, int]: A tuple containing the list of all countries, the total number of countries, and the total number of pages
        """
        return self.country_repository.get_all_countries(skip=skip, limit=limit)

    def update_country(self, country_id: int, country: CountryEntity) -> CountryEntity:
        """
        Update a country

        Args:
            country_id: int
            country: CountryEntity
        Returns:
            CountryEntity: The updated country
        Raises:
            CountryNotFoundError: If the country does not exist
            CountryAlreadyExistsError: If updating would create a duplicate name or code
        """
        try:
            return self.country_repository.update_country(country_id, country)
        except UniqueConstraintFailure:
            raise DuplicateError(
                "A country with this name or code already exists",
                resource_type="COUNTRY",
            )

    def delete_country(self, country_id: int) -> bool:
        """
        Delete a country

        Args:
            country_id: int
        Returns:
            bool: True if the country was deleted, False otherwise
        """
        return self.country_repository.delete_country(country_id)

    
