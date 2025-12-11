"""
Cab service for managing cab operations.

Provides business logic for cab registration, state management, and location updates.
"""

import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from src.models.cab import Cab
from src.models.city import City
from src.enums.cab_state import CabState
from src.repositories.cab_repository import CabRepository
from src.repositories.city_repository import CityRepository


class CabService:
    """
    Service layer for cab management operations.

    Handles cab registration, state transitions, location changes,
    and snapshot loading.
    """

    def __init__(
        self,
        city_repository: CityRepository,
        cab_repository: Optional[CabRepository] = None,
    ):
        """
        Initialize CabService.

        Args:
            city_repository: Repository for city data (required for validation)
            cab_repository: Repository for cab data (creates new if None)
        """
        self.city_repo = city_repository
        self.cab_repo = cab_repository or CabRepository()

    def register_cab(
        self,
        registration_number: str,
        model: str,
        city_id: str,
        timestamp: Optional[datetime] = None,
    ) -> Cab:
        """
        Register a new cab in the system.

        Args:
            registration_number: Vehicle registration (e.g., "DL-01-AB-1234")
            model: Vehicle model name
            city_id: Initial city location
            timestamp: Registration time (defaults to now)

        Returns:
            Created Cab instance

        Raises:
            ValueError: If city doesn't exist or registration number is empty
        """
        if not registration_number or not registration_number.strip():
            raise ValueError("Registration number cannot be empty")

        if not model or not model.strip():
            raise ValueError("Model cannot be empty")

        # Validate city exists
        city = self.city_repo.get_by_id(city_id)
        if not city:
            raise ValueError(f"City with ID {city_id} not found")

        cab = Cab(
            id=str(uuid.uuid4()),
            registration_number=registration_number.strip(),
            model=model.strip(),
            current_city=city,
            state=CabState.IDLE,
            registered_at=timestamp or datetime.now(),
        )

        self.cab_repo.add(cab)
        return cab

    def _change_state(
        self, cab_id: str, new_state: CabState, timestamp: Optional[datetime] = None
    ) -> Cab:
        """
        Internal method to change cab state.

        This is a protected method (prefix with _) and should only be called
        by public business operation methods, not directly by external code.

        Args:
            cab_id: Unique cab identifier
            new_state: New state to transition to
            timestamp: When state change occurred (defaults to now)

        Returns:
            Updated Cab instance

        Raises:
            ValueError: If cab not found
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        cab.change_state(new_state, timestamp or datetime.now())
        self.cab_repo.update(cab)
        return cab

    def send_to_maintenance(
        self, cab_id: str, timestamp: Optional[datetime] = None
    ) -> Cab:
        """
        Send a cab to maintenance.

        Business operation that transitions cab to MAINTENANCE state.

        Args:
            cab_id: Unique cab identifier
            timestamp: When maintenance started (defaults to now)

        Returns:
            Updated Cab instance

        Raises:
            ValueError: If cab not found or cab is currently ON_TRIP
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        if cab.state == CabState.ON_TRIP:
            raise ValueError("Cannot send cab to maintenance while ON_TRIP")

        return self._change_state(cab_id, CabState.MAINTENANCE, timestamp)

    def return_from_maintenance(
        self, cab_id: str, timestamp: Optional[datetime] = None
    ) -> Cab:
        """
        Return a cab from maintenance to service.

        Business operation that transitions cab from MAINTENANCE to IDLE state.

        Args:
            cab_id: Unique cab identifier
            timestamp: When maintenance completed (defaults to now)

        Returns:
            Updated Cab instance

        Raises:
            ValueError: If cab not found or not in MAINTENANCE
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        if cab.state != CabState.MAINTENANCE:
            raise ValueError(
                f"Cab is not in MAINTENANCE state (current: {cab.state.value})"
            )

        return self._change_state(cab_id, CabState.IDLE, timestamp)

    def change_cab_city(
        self, cab_id: str, city_id: str, timestamp: Optional[datetime] = None
    ) -> Cab:
        """
        Move a cab to a different city.

        Args:
            cab_id: Unique cab identifier
            city_id: Destination city ID
            timestamp: When move occurred (defaults to now)

        Returns:
            Updated Cab instance

        Raises:
            ValueError: If cab/city not found or cab is ON_TRIP
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        city = self.city_repo.get_by_id(city_id)
        if not city:
            raise ValueError(f"City with ID {city_id} not found")

        cab.change_city(city, timestamp or datetime.now())
        self.cab_repo.update(cab)
        return cab

    def get_cab(self, cab_id: str) -> Cab:
        """
        Retrieve a cab by ID.

        Args:
            cab_id: Unique cab identifier

        Returns:
            Cab instance

        Raises:
            ValueError: If cab not found
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")
        return cab

    def get_all_cabs(self) -> List[Cab]:
        """
        Retrieve all cabs.

        Returns:
            List of all Cab instances
        """
        return self.cab_repo.get_all()

    def load_snapshot(self, snapshot_data: List[Dict[str, Any]]) -> None:
        """
        Load cab snapshot data into the system.

        Snapshot format: List of {"cab_id": str, "state": str, "city_id": str|None}

        Args:
            snapshot_data: List of cab state snapshots

        Raises:
            ValueError: If snapshot data is invalid
        """
        for entry in snapshot_data:
            cab_id = entry.get("cab_id")
            state_str = entry.get("state")
            city_id = entry.get("city_id")

            if not cab_id or not state_str:
                raise ValueError("Invalid snapshot entry: missing cab_id or state")

            # Get cab
            cab = self.cab_repo.get_by_id(cab_id)
            if not cab:
                raise ValueError(f"Cab with ID {cab_id} not found in snapshot load")

            # Parse state
            try:
                new_state = CabState.from_string(state_str)
            except ValueError as e:
                raise ValueError(f"Invalid state in snapshot: {state_str}") from e

            # Update state if different
            if cab.state != new_state:
                cab.change_state(new_state, datetime.now())

            # Update city if provided and not ON_TRIP
            if city_id and new_state != CabState.ON_TRIP:
                city = self.city_repo.get_by_id(city_id)
                if not city:
                    raise ValueError(f"City with ID {city_id} not found in snapshot")
                cab.change_city(city, datetime.now())

            self.cab_repo.update(cab)

    def get_current_snapshot(self) -> List[Dict[str, Any]]:
        """
        Get current snapshot of all cabs.

        Returns:
            List of cab snapshots in format {"cab_id", "state", "city_id"}
        """
        snapshot = []
        for cab in self.cab_repo.get_all():
            snapshot.append(
                {
                    "cab_id": cab.id,
                    "registration_number": cab.registration_number,
                    "state": cab.state.value,
                    "city_id": (
                        cab.current_city.id if cab.state != CabState.ON_TRIP else None
                    ),
                    "city_name": (
                        cab.current_city.name
                        if cab.state != CabState.ON_TRIP
                        else "ON_TRIP"
                    ),
                }
            )
        return snapshot
