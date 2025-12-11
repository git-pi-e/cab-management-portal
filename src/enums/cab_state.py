"""
Cab state enumeration defining all possible states a cab can be in.

This enum is used to enforce type safety and valid state transitions
throughout the cab management system.
"""

from enum import Enum


class CabState(Enum):
    """
    Enumeration of all possible cab states.

    States:
        IDLE: Cab is available and ready for booking
        ON_TRIP: Cab is currently serving a customer
        MAINTENANCE: Cab is undergoing maintenance (extensible state)
        OUT_OF_SERVICE: Cab is permanently decommissioned
    """

    IDLE = "idle"
    ON_TRIP = "on_trip"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"

    def __str__(self):
        """String representation of the state."""
        return self.value

    @classmethod
    def from_string(cls, state_str: str):
        """
        Create CabState from string value.

        Args:
            state_str: String representation of state (case-insensitive)

        Returns:
            CabState enum value

        Raises:
            ValueError: If state_str is not a valid state
        """
        state_str = state_str.lower()
        for state in cls:
            if state.value == state_str:
                return state
        raise ValueError(f"Invalid cab state: {state_str}")
