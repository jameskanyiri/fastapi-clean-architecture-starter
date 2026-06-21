from abc import ABC, abstractmethod

from app.features.country.domain.country_entity import CountryEntity


class CountryRepositoryInterface(ABC):
    """Persistence contract required by the country application service."""

    @abstractmethod
    def create_country(self, country: CountryEntity) -> CountryEntity:
        """
        Create a country

        Args:
            country: CountryEntity
        Returns:
            CountryEntity: The created country
        """
        pass

    @abstractmethod
    def get_country(self, country_id: int) -> CountryEntity:
        """
        Get a country by id

        Args:
            country_id: int
        Returns:
            CountryEntity: The country
        """
        pass

    @abstractmethod
    def get_all_countries(
        self,
        skip: int,
        limit: int,
    ) -> tuple[list[CountryEntity], int, int]:
        """
        Get all countries

        Args:
            skip: int
            limit: int
        Returns:
            tuple[list[CountryEntity], int, int]: A tuple containing the list of all countries, the total number of countries, and the total number of pages
        """
        pass

    @abstractmethod
    def update_country(self, country_id: int, country: CountryEntity) -> CountryEntity:
        """
        Update a country

        Args:
            country_id: int
            country: CountryEntity
        Returns:
            CountryEntity: The updated country
        """
        pass

    @abstractmethod
    def delete_country(self, country_id: int) -> bool:
        """
        Delete a country

        Args:
            country_id: int
        Returns:
            bool: True if the country was deleted, False otherwise
        """
        pass
