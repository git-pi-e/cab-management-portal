"""
Cab repository for managing cab data storage and retrieval.

Provides efficient querying by state, city, and other criteria.
"""

from typing import Dict, List, Optional
from src.models.cab import Cab
from src.enums.cab_state import CabState


class CabRepository:
    """
    Repository for Cab entities.

    Provides in-memory storage with CRUD operations and specialized queries
    for filtering by state, city, and availability.
    """

    def __init__(self):
        """Initialize empty cab storage."""
        self._cabs: Dict[str, Cab] = {}

    def add(self, cab: Cab) -> None:
        """
        Add a cab to the repository.

        Args:
            cab: Cab instance to add

        Raises:
            ValueError: If cab with same ID already exists
        """
        if cab.id in self._cabs:
            raise ValueError(f"Cab with ID {cab.id} already exists")

        self._cabs[cab.id] = cab

    def get_by_id(self, cab_id: str) -> Optional[Cab]:
        """
        Retrieve a cab by its ID.

        Args:
            cab_id: Unique cab identifier

        Returns:
            Cab instance if found, None otherwise
        """
        return self._cabs.get(cab_id)

    def get_all(self) -> List[Cab]:
        """
        Retrieve all cabs.

        Returns:
            List of all Cab instances
        """
        return list(self._cabs.values())

    def get_by_state(self, state: CabState) -> List[Cab]:
        """
        Retrieve all cabs in a specific state.

        Args:
            state: CabState to filter by

        Returns:
            List of cabs in the specified state
        """
        return [cab for cab in self._cabs.values() if cab.state == state]

    def get_by_city(self, city_id: str) -> List[Cab]:
        """
        Retrieve all cabs in a specific city.

        Args:
            city_id: City identifier to filter by

        Returns:
            List of cabs in the specified city
        """
        return [cab for cab in self._cabs.values() if cab.current_city.id == city_id]

    def get_available_in_city(self, city_id: str) -> List[Cab]:
        """
        Retrieve all available (IDLE) cabs in a specific city.

        This is a common query for booking operations.

        Args:
            city_id: City identifier

        Returns:
            List of IDLE cabs in the specified city
        """
        return [
            cab for cab in self._cabs.values()
            if cab.current_city.id == city_id and cab.state == CabState.IDLE
        ]

    def update(self, cab: Cab) -> None:
        """
        Update an existing cab.

        Args:
            cab: Cab instance with updated data

        Raises:
            ValueError: If cab doesn't exist
        """
        if cab.id not in self._cabs:
            raise ValueError(f"Cab with ID {cab.id} not found")

        self._cabs[cab.id] = cab

    def delete(self, cab_id: str) -> bool:
        """
        Delete a cab from the repository.

        Args:
            cab_id: ID of cab to delete

        Returns:
            True if deleted, False if not found
        """
        if cab_id in self._cabs:
            del self._cabs[cab_id]
            return True
        return False

    def count(self) -> int:
        """
        Get total number of cabs.

        Returns:
            Count of cabs in repository
        """
        return len(self._cabs)
