"""
Unit tests for BookingService.

Tests cab booking, trip completion, and allocation strategy integration.
"""

import pytest
from datetime import datetime, timedelta
from src.services.cab_service import CabService
from src.services.city_service import CityService
from src.services.booking_service import BookingService
from src.enums.cab_state import CabState


class TestBookingService:
    """Test suite for BookingService"""

    def setup_method(self):
        """Set up test fixtures before each test"""
        self.city_service = CityService()
        self.cab_service = CabService(self.city_service.city_repo)
        self.booking_service = BookingService(self.cab_service.cab_repo)

        # Create test city
        self.delhi = self.city_service.onboard_city("Delhi")

    def test_book_cab_success(self):
        """Test successful cab booking"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        booking = self.booking_service.book_cab(self.delhi.id)

        assert booking is not None
        assert booking.cab_id == cab.id
        assert booking.city_id == self.delhi.id

        # Verify cab state changed
        updated_cab = self.cab_service.get_cab(cab.id)
        assert updated_cab.state == CabState.ON_TRIP

    def test_book_cab_no_available_cabs(self):
        """Test booking when no cabs available"""
        with pytest.raises(ValueError, match="No cabs available"):
            self.booking_service.book_cab(self.delhi.id)

    def test_book_cab_all_cabs_busy(self):
        """Test booking when all cabs are ON_TRIP"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        # Simulate a cab already on a trip (BookingService does this internally)
        from datetime import datetime

        cab.change_state(CabState.ON_TRIP, datetime.now())
        self.cab_service.cab_repo.update(cab)

        with pytest.raises(ValueError, match="No cabs available"):
            self.booking_service.book_cab(self.delhi.id)

    def test_book_cab_longest_idle_strategy(self):
        """Test that longest idle cab is selected"""
        # Register cabs at different times
        base_time = datetime.now()

        cab1 = self.cab_service.register_cab(
            "DL-01", "Model1", self.delhi.id, timestamp=base_time - timedelta(hours=2)
        )
        cab2 = self.cab_service.register_cab(
            "DL-02", "Model2", self.delhi.id, timestamp=base_time - timedelta(hours=1)
        )

        # cab1 has been idle longer, should be selected
        booking = self.booking_service.book_cab(self.delhi.id)

        assert booking.cab_id == cab1.id

    def test_complete_trip_success(self):
        """Test successful trip completion"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        booking = self.booking_service.book_cab(self.delhi.id)

        completed_booking = self.booking_service.complete_trip(booking.id)

        assert completed_booking.is_completed()
        assert completed_booking.trip_end_time is not None

        # Verify cab returned to IDLE
        updated_cab = self.cab_service.get_cab(cab.id)
        assert updated_cab.state == CabState.IDLE

    def test_complete_trip_already_completed(self):
        """Test completing an already completed trip"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        booking = self.booking_service.book_cab(self.delhi.id)
        self.booking_service.complete_trip(booking.id)

        with pytest.raises(ValueError, match="already completed"):
            self.booking_service.complete_trip(booking.id)

    def test_complete_trip_not_found(self):
        """Test completing non-existent booking"""
        with pytest.raises(ValueError, match="Booking with ID .* not found"):
            self.booking_service.complete_trip("invalid-id")

    def test_get_booking(self):
        """Test retrieving a booking"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        booking = self.booking_service.book_cab(self.delhi.id)

        retrieved = self.booking_service.get_booking(booking.id)

        assert retrieved.id == booking.id
        assert retrieved.cab_id == booking.cab_id

    def test_multiple_bookings_sequential(self):
        """Test multiple sequential bookings"""
        cab1 = self.cab_service.register_cab("DL-01", "Model1", self.delhi.id)
        cab2 = self.cab_service.register_cab("DL-02", "Model2", self.delhi.id)

        booking1 = self.booking_service.book_cab(self.delhi.id)
        booking2 = self.booking_service.book_cab(self.delhi.id)

        assert booking1.cab_id != booking2.cab_id
        assert {booking1.cab_id, booking2.cab_id} == {cab1.id, cab2.id}
