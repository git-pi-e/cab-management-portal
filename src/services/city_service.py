"""
City service for managing city operations.

Provides business logic for city onboarding and management.
"""

import uuid
from datetime import datetime
from typing import List, Optional
from src.models.city import City
from src.repositories.city_repository import CityRepository


class CityService:
    """
    Service layer for city management operations.

    Handles city onboarding, retrieval, and validation.
    """

    def __init__(self, city_repository: Optional[CityRepository] = None):
        """
        Initialize CityService.

        Args:
            city_repository: Repository for city data (creates new if None)
        """
        self.city_repo = city_repository or CityRepository()

    def onboard_city(self, name: str) -> City:
        """
        Onboard a new city to the system.

        Args:
            name: Name of the city

        Returns:
            Created City instance

        Raises:
            ValueError: If city name is empty
        """
        if not name or not name.strip():
            raise ValueError("City name cannot be empty")

        city = City(
            id=str(uuid.uuid4()),
            name=name.strip(),
            added_at=datetime.now()
        )

        self.city_repo.add(city)
        return city

    def get_city(self, city_id: str) -> City:
        """
        Retrieve a city by ID.

        Args:
            city_id: Unique city identifier

        Returns:
            City instance

        Raises:
            ValueError: If city not found
        """
        city = self.city_repo.get_by_id(city_id)
        if not city:
            raise ValueError(f"City with ID {city_id} not found")
        return city

    def get_all_cities(self) -> List[City]:
        """
        Retrieve all cities.

        Returns:
            List of all City instances
        """
        return self.city_repo.get_all()

    def city_exists(self, city_id: str) -> bool:
        """
        Check if a city exists.

        Args:
            city_id: City identifier

        Returns:
            True if city exists, False otherwise
        """
        return self.city_repo.exists(city_id)
