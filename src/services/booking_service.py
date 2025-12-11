"""
Booking service for managing cab bookings and trip operations.

Orchestrates cab allocation using pluggable strategies and manages trip lifecycle.
"""

import uuid
from datetime import datetime
from typing import List, Optional
from src.models.booking import Booking
from src.models.cab import Cab
from src.enums.cab_state import CabState
from src.repositories.cab_repository import CabRepository
from src.repositories.booking_repository import BookingRepository
from src.strategies.allocation_strategy import AllocationStrategy
from src.strategies.idle_time_strategy import IdleTimeStrategy


class BookingService:
    """
    Service layer for booking operations.

    Handles cab allocation, booking creation, and trip completion.
    Uses Strategy pattern for flexible allocation algorithms.
    """

    def __init__(
        self,
        cab_repository: CabRepository,
        booking_repository: Optional[BookingRepository] = None,
        allocation_strategy: Optional[AllocationStrategy] = None
    ):
        """
        Initialize BookingService.

        Args:
            cab_repository: Repository for cab data
            booking_repository: Repository for booking data (creates new if None)
            allocation_strategy: Strategy for cab allocation (defaults to IdleTimeStrategy)
        """
        self.cab_repo = cab_repository
        self.booking_repo = booking_repository or BookingRepository()
        self.strategy = allocation_strategy or IdleTimeStrategy()

    def book_cab(
        self,
        city_id: str,
        timestamp: Optional[datetime] = None
    ) -> Booking:
        """
        Book a cab in a specific city.

        Uses the configured allocation strategy to select the best available cab.

        Args:
            city_id: City where cab is needed
            timestamp: Booking time (defaults to now)

        Returns:
            Created Booking instance

        Raises:
            ValueError: If no cabs available in the city
        """
        booking_time = timestamp or datetime.now()

        # Get available cabs in the city
        available_cabs = self.cab_repo.get_available_in_city(city_id)

        if not available_cabs:
            raise ValueError(f"No cabs available in city {city_id}")

        # Use strategy to select cab
        selected_cab = self.strategy.select_cab(available_cabs, city_id, booking_time)

        if not selected_cab:
            raise ValueError("Allocation strategy failed to select a cab")

        # Change cab state to ON_TRIP
        selected_cab.change_state(CabState.ON_TRIP, booking_time)
        self.cab_repo.update(selected_cab)

        # Create booking
        booking = Booking(
            id=str(uuid.uuid4()),
            cab_id=selected_cab.id,
            city_id=city_id,
            booking_time=booking_time,
            trip_start_time=booking_time
        )

        self.booking_repo.add(booking)
        return booking

    def complete_trip(
        self,
        booking_id: str,
        timestamp: Optional[datetime] = None
    ) -> Booking:
        """
        Complete a trip and return cab to IDLE state.

        Args:
            booking_id: Unique booking identifier
            timestamp: Trip end time (defaults to now)

        Returns:
            Updated Booking instance

        Raises:
            ValueError: If booking not found or already completed
        """
        booking = self.booking_repo.get_by_id(booking_id)
        if not booking:
            raise ValueError(f"Booking with ID {booking_id} not found")

        if booking.is_completed():
            raise ValueError(f"Booking {booking_id} is already completed")

        end_time = timestamp or datetime.now()

        # Complete the booking
        booking.complete_trip(end_time)
        self.booking_repo.update(booking)

        # Return cab to IDLE state
        cab = self.cab_repo.get_by_id(booking.cab_id)
        if cab:
            cab.change_state(CabState.IDLE, end_time)
            self.cab_repo.update(cab)

        return booking

    def get_booking(self, booking_id: str) -> Booking:
        """
        Retrieve a booking by ID.

        Args:
            booking_id: Unique booking identifier

        Returns:
            Booking instance

        Raises:
            ValueError: If booking not found
        """
        booking = self.booking_repo.get_by_id(booking_id)
        if not booking:
            raise ValueError(f"Booking with ID {booking_id} not found")
        return booking

    def get_all_bookings(self) -> List[Booking]:
        """
        Retrieve all bookings.

        Returns:
            List of all Booking instances
        """
        return self.booking_repo.get_all()

    def get_booking_history(self) -> List[Booking]:
        """
        Retrieve complete booking history.

        Returns:
            List of all bookings ever created
        """
        return self.booking_repo.get_history()
