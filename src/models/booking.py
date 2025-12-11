"""
Booking model representing a cab reservation and trip
"""

from datetime import datetime, timedelta
from typing import Optional


class Booking:
    """
    Represents a cab booking and trip.

    Tracks the complete lifecycle of a booking from creation to trip completion.

    Attributes:
        id: Unique booking identifier
        cab_id: ID of the assigned cab
        city_id: ID of the city where booking was made
        booking_time: When booking was created
        trip_start_time: When trip started (usually same as booking_time)
        trip_end_time: When trip completed (None if ongoing)
    """

    def __init__(
        self,
        id: str,
        cab_id: str,
        city_id: str,
        booking_time: datetime,
        trip_start_time: Optional[datetime] = None,
        trip_end_time: Optional[datetime] = None
    ):
        """
        Initialize a Booking instance.

        Args:
            id: Unique booking identifier
            cab_id: Assigned cab ID
            city_id: Booking city ID
            booking_time: When booking was created
            trip_start_time: Trip start (defaults to booking_time)
            trip_end_time: Trip end (None for ongoing trips)
        """
        self.id = id
        self.cab_id = cab_id
        self.city_id = city_id
        self.booking_time = booking_time
        self.trip_start_time = trip_start_time or booking_time
        self.trip_end_time = trip_end_time

    def complete_trip(self, timestamp: datetime) -> None:
        """
        Mark the trip as completed.

        Args:
            timestamp: When the trip ended

        Raises:
            ValueError: If trip is already completed
        """
        if self.trip_end_time is not None:
            raise ValueError("Trip is already completed")

        self.trip_end_time = timestamp

    def get_trip_duration(self) -> Optional[timedelta]:
        """
        Calculate the duration of the trip.

        Returns:
            Trip duration if completed, None if ongoing
        """
        if self.trip_end_time is None:
            return None

        return self.trip_end_time - self.trip_start_time

    def is_completed(self) -> bool:
        """
        Check if trip is completed.

        Returns:
            True if trip has ended, False if ongoing
        """
        return self.trip_end_time is not None

    def __repr__(self):
        """Developer-friendly representation."""
        status = "completed" if self.is_completed() else "ongoing"
        return (
            f"Booking(id='{self.id}', cab_id='{self.cab_id}', "
            f"city_id='{self.city_id}', status={status})"
        )

    def __str__(self):
        """Human-readable representation."""
        status = "completed" if self.is_completed() else "ongoing"
        return f"Booking {self.id} ({status})"
