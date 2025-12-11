"""
Booking repository for managing booking data storage and retrieval.

Maintains both active bookings and complete history for analytics.
"""

from datetime import datetime
from typing import Dict, List, Optional
from src.models.booking import Booking


class BookingRepository:
    """
    Repository for Booking entities.

    Maintains active bookings and complete history for analytics queries.
    Provides filtering by cab, city, and time range.
    """

    def __init__(self):
        """Initialize empty booking storage."""
        self._bookings: Dict[str, Booking] = {}
        self._booking_history: List[Booking] = []

    def add(self, booking: Booking) -> None:
        """
        Add a booking to the repository.

        Booking is added to both active bookings and history.

        Args:
            booking: Booking instance to add

        Raises:
            ValueError: If booking with same ID already exists
        """
        if booking.id in self._bookings:
            raise ValueError(f"Booking with ID {booking.id} already exists")

        self._bookings[booking.id] = booking
        self._booking_history.append(booking)

    def get_by_id(self, booking_id: str) -> Optional[Booking]:
        """
        Retrieve a booking by its ID.

        Args:
            booking_id: Unique booking identifier

        Returns:
            Booking instance if found, None otherwise
        """
        return self._bookings.get(booking_id)

    def get_all(self) -> List[Booking]:
        """
        Retrieve all active bookings.

        Returns:
            List of all Booking instances
        """
        return list(self._bookings.values())

    def get_history(self) -> List[Booking]:
        """
        Get complete booking history.

        Returns:
            List of all bookings ever created
        """
        return self._booking_history.copy()

    def get_active_bookings(self) -> List[Booking]:
        """
        Get all active (incomplete) bookings.

        Returns:
            List of bookings that have not been completed yet
        """
        return [
            booking for booking in self._bookings.values() if not booking.trip_end_time
        ]

    def get_by_cab(self, cab_id: str) -> List[Booking]:
        """
        Retrieve all bookings for a specific cab.

        Args:
            cab_id: Cab identifier

        Returns:
            List of bookings for the specified cab
        """
        return [b for b in self._booking_history if b.cab_id == cab_id]

    def get_by_city(self, city_id: str) -> List[Booking]:
        """
        Retrieve all bookings in a specific city.

        Args:
            city_id: City identifier

        Returns:
            List of bookings in the specified city
        """
        return [b for b in self._booking_history if b.city_id == city_id]

    def get_by_time_range(
        self, start_time: datetime, end_time: datetime
    ) -> List[Booking]:
        """
        Retrieve bookings within a time range.

        Args:
            start_time: Start of time range (inclusive)
            end_time: End of time range (inclusive)

        Returns:
            List of bookings created within the time range
        """
        return [
            b for b in self._booking_history if start_time <= b.booking_time <= end_time
        ]

    def update(self, booking: Booking) -> None:
        """
        Update an existing booking.

        Args:
            booking: Booking instance with updated data

        Raises:
            ValueError: If booking doesn't exist
        """
        if booking.id not in self._bookings:
            raise ValueError(f"Booking with ID {booking.id} not found")

        self._bookings[booking.id] = booking

    def delete(self, booking_id: str) -> bool:
        """
        Delete a booking from active bookings.

        Note: Booking remains in history for analytics.

        Args:
            booking_id: ID of booking to delete

        Returns:
            True if deleted, False if not found
        """
        if booking_id in self._bookings:
            del self._bookings[booking_id]
            return True
        return False

    def count(self) -> int:
        """
        Get total number of active bookings.

        Returns:
            Count of active bookings
        """
        return len(self._bookings)

    def count_history(self) -> int:
        """
        Get total number of bookings in history.

        Returns:
            Count of all bookings ever created
        """
        return len(self._booking_history)
