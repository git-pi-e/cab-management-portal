"""
City model representing a location where cab services are provided
"""

from datetime import datetime
from typing import Optional


class City:
    """
    Represents a city where cab services operate.

    Attributes:
        id: Unique identifier for the city
        name: Human-readable city name
        added_at: Timestamp when city was onboarded
    """

    def __init__(self, id: str, name: str, added_at: Optional[datetime] = None):
        """
        Initialize a City instance.

        Args:
            id: Unique identifier
            name: City name
            added_at: Timestamp of onboarding (defaults to current time)
        """
        self.id = id
        self.name = name
        self.added_at = added_at or datetime.now()

    def __str__(self):
        """String representation of the city."""
        return self.name

    def __repr__(self):
        """Developer-friendly representation."""
        return f"City(id='{self.id}', name='{self.name}')"

    def __eq__(self, other):
        """Equality comparison based on ID."""
        if not isinstance(other, City):
            return False
        return self.id == other.id

    def __hash__(self):
        """Hash based on ID for use in sets/dicts."""
        return hash(self.id)
