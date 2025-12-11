"""
City repository for managing city data storage and retrieval.

Implements the Repository pattern to separate data access from business logic.
"""

from typing import Dict, List, Optional
from src.models.city import City


class CityRepository:
    """
    Repository for City entities.

    Provides in-memory storage with CRUD operations and queries.
    Can be easily replaced with database implementation.
    """

    def __init__(self):
        """Initialize empty city storage."""
        self._cities: Dict[str, City] = {}

    def add(self, city: City) -> None:
        """
        Add a city to the repository.

        Args:
            city: City instance to add

        Raises:
            ValueError: If city with same ID already exists
        """
        if city.id in self._cities:
            raise ValueError(f"City with ID {city.id} already exists")

        self._cities[city.id] = city

    def get_by_id(self, city_id: str) -> Optional[City]:
        """
        Retrieve a city by its ID.

        Args:
            city_id: Unique city identifier

        Returns:
            City instance if found, None otherwise
        """
        return self._cities.get(city_id)

    def get_all(self) -> List[City]:
        """
        Retrieve all cities.

        Returns:
            List of all City instances
        """
        return list(self._cities.values())

    def exists(self, city_id: str) -> bool:
        """
        Check if a city exists.

        Args:
            city_id: City identifier to check

        Returns:
            True if city exists, False otherwise
        """
        return city_id in self._cities

    def delete(self, city_id: str) -> bool:
        """
        Delete a city from the repository.

        Args:
            city_id: ID of city to delete

        Returns:
            True if deleted, False if not found
        """
        if city_id in self._cities:
            del self._cities[city_id]
            return True
        return False

    def count(self) -> int:
        """
        Get total number of cities.

        Returns:
            Count of cities in repository
        """
        return len(self._cities)
