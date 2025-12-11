"""
Cab model representing a vehicle in the cab management system.

Core entity that maintaining state, location, and history
"""

from datetime import datetime, timedelta
from typing import List, Optional
from src.enums.cab_state import CabState
from src.models.city import City
from src.models.state_transition import StateTransition


class Cab:
    """
    Represents a cab in the management system.

    Maintains current state, location, and complete state history for analytics.

    Attributes:
        id: Unique identifier
        registration_number: Vehicle registration number (e.g., "DL-01-AB-1234")
        model: Vehicle model name
        current_city: City where cab is currently located
        state: Current operational state
        last_state_change: Timestamp of last state transition
        registered_at: When cab was added to system
        state_history: Complete list of all state transitions
    """

    def __init__(
        self,
        id: str,
        registration_number: str,
        model: str,
        current_city: City,
        state: CabState = CabState.IDLE,
        registered_at: Optional[datetime] = None
    ):
        """
        Initialize a Cab instance.

        Args:
            id: Unique identifier
            registration_number: Vehicle registration
            model: Vehicle model
            current_city: Initial city location
            state: Initial state (defaults to IDLE)
            registered_at: Registration timestamp (defaults to now)
        """
        self.id = id
        self.registration_number = registration_number
        self.model = model
        self.current_city = current_city
        self.state = state
        self.registered_at = registered_at or datetime.now()
        self.last_state_change = self.registered_at
        self.state_history: List[StateTransition] = []

        # Record initial state
        initial_transition = StateTransition(
            cab_id=self.id,
            from_state=None,
            to_state=state,
            timestamp=self.registered_at,
            city_id=current_city.id
        )
        self.state_history.append(initial_transition)

    def change_state(self, new_state: CabState, timestamp: datetime) -> None:
        """
        Change the cab's state and record the transition.

        Args:
            new_state: The new state to transition to
            timestamp: When the state change occurred

        Raises:
            ValueError: If new_state is the same as current state
        """
        if new_state == self.state:
            raise ValueError(f"Cab is already in state {new_state}")

        # Record the transition
        transition = StateTransition(
            cab_id=self.id,
            from_state=self.state,
            to_state=new_state,
            timestamp=timestamp,
            city_id=self.current_city.id if new_state != CabState.ON_TRIP else None
        )
        self.state_history.append(transition)

        # Update state
        self.state = new_state
        self.last_state_change = timestamp

    def change_city(self, new_city: City, timestamp: datetime) -> None:
        """
        Move the cab to a different city.

        Args:
            new_city: The city to move to
            timestamp: When the move occurred

        Raises:
            ValueError: If cab is currently ON_TRIP
        """
        if self.state == CabState.ON_TRIP:
            raise ValueError("Cannot change city while cab is on a trip")

        self.current_city = new_city

    def get_idle_duration(self, current_time: datetime) -> timedelta:
        """
        Calculate how long the cab has been idle.

        Args:
            current_time: Reference time for calculation

        Returns:
            Time duration the cab has been idle

        Raises:
            ValueError: If cab is not currently in IDLE state
        """
        if self.state != CabState.IDLE:
            raise ValueError(f"Cab is not idle, current state: {self.state}")

        return current_time - self.last_state_change

    def is_available(self) -> bool:
        """
        Check if cab is available for booking.

        Returns:
            True if cab is in IDLE state, False otherwise
        """
        return self.state == CabState.IDLE

    def __repr__(self):
        """Developer-friendly representation."""
        return (
            f"Cab(id='{self.id}', reg='{self.registration_number}', "
            f"state={self.state.value}, city='{self.current_city.name}')"
        )

    def __str__(self):
        """Human-readable representation."""
        return f"{self.registration_number} ({self.state.value}) in {self.current_city.name}"
