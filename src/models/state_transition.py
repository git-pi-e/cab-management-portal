"""
StateTransition model for tracking cab state changes over time.

Also provides an audit trail of all state changes for analytics and history tracking
"""

from datetime import datetime
from typing import Optional
from src.enums.cab_state import CabState


class StateTransition:
    """
    Represents a single state transition event for a cab.

    Also used to maintain a complete history of state changes,
    enabling analytics like idle time calculation and demand patterns

    Attributes:
        cab_id: ID of the cab that transitioned
        from_state: Previous state (None for initial registration)
        to_state: New state after transition
        timestamp: When the transition occurred
        city_id: City where cab was located during transition (None if ON_TRIP)
    """

    def __init__(
        self,
        cab_id: str,
        from_state: Optional[CabState],
        to_state: CabState,
        timestamp: datetime,
        city_id: Optional[str] = None
    ):
        """
        Initialize a StateTransition.

        Args:
            cab_id: Unique identifier of the cab
            from_state: Previous state (None for initial state)
            to_state: New state
            timestamp: When transition occurred
            city_id: City ID (None if state is ON_TRIP)
        """
        self.cab_id = cab_id
        self.from_state = from_state
        self.to_state = to_state
        self.timestamp = timestamp
        self.city_id = city_id

    def __repr__(self):
        """Developer-friendly representation."""
        from_str = self.from_state.value if self.from_state else "None"
        return (
            f"StateTransition(cab_id='{self.cab_id}', "
            f"{from_str} -> {self.to_state.value}, "
            f"at {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')})"
        )

    def __str__(self):
        """Human-readable representation."""
        from_str = self.from_state.value if self.from_state else "INITIAL"
        return f"{from_str} -> {self.to_state.value} at {self.timestamp.strftime('%H:%M:%S')}"
