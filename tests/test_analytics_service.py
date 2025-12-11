"""
Unit tests for AnalyticsService.

Tests idle time calculation, cab history, and demand analysis.
"""

import pytest
from datetime import datetime, timedelta
from src.services.cab_service import CabService
from src.services.city_service import CityService
from src.services.booking_service import BookingService
from src.services.analytics_service import AnalyticsService
from src.enums.cab_state import CabState


class TestAnalyticsService:
    """Test suite for AnalyticsService."""

    def setup_method(self):
        """Set up test fixtures before each test."""
        self.city_service = CityService()
        self.cab_service = CabService(self.city_service.city_repo)
        self.booking_service = BookingService(self.cab_service.cab_repo)
        self.analytics_service = AnalyticsService(
            self.cab_service.cab_repo, self.booking_service.booking_repo
        )

        # Create test cities
        self.delhi = self.city_service.onboard_city("Delhi")
        self.mumbai = self.city_service.onboard_city("Mumbai")

    def test_get_idle_time_simple(self):
        """Test idle time calculation for simple case."""
        base_time = datetime.now()

        # Register cab (starts IDLE)
        cab = self.cab_service.register_cab(
            "DL-01", "Model", self.delhi.id, timestamp=base_time
        )

        # Calculate idle time after 1 hour
        end_time = base_time + timedelta(hours=1)
        idle_minutes = self.analytics_service.get_idle_time(cab.id, base_time, end_time)

        # Should be approximately 60 minutes
        assert 59 <= idle_minutes <= 61

    def test_get_idle_time_with_trip(self):
        """Test idle time calculation with a trip in between."""
        base_time = datetime.now()

        # Register cab
        cab = self.cab_service.register_cab(
            "DL-01", "Model", self.delhi.id, timestamp=base_time
        )

        # Idle for 30 minutes
        trip_start = base_time + timedelta(minutes=30)
        # Simulate trip (state changes happen internally in BookingService)
        cab.change_state(CabState.ON_TRIP, trip_start)
        self.cab_service.cab_repo.update(cab)

        # Trip for 20 minutes
        trip_end = trip_start + timedelta(minutes=20)
        cab.change_state(CabState.IDLE, trip_end)
        self.cab_service.cab_repo.update(cab)

        # Idle for 10 more minutes
        end_time = trip_end + timedelta(minutes=10)

        # Total idle time should be 30 + 10 = 40 minutes
        idle_minutes = self.analytics_service.get_idle_time(cab.id, base_time, end_time)

        assert 39 <= idle_minutes <= 41

    def test_get_cab_history(self):
        """Test retrieving cab state history."""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        # Simulate state changes
        from datetime import datetime

        cab.change_state(CabState.ON_TRIP, datetime.now())
        self.cab_service.cab_repo.update(cab)
        cab.change_state(CabState.IDLE, datetime.now())
        self.cab_service.cab_repo.update(cab)

        history = self.analytics_service.get_cab_history(cab.id)

        assert len(history) == 3  # Initial IDLE + ON_TRIP + IDLE
        assert history[0].to_state == CabState.IDLE
        assert history[1].to_state == CabState.ON_TRIP
        assert history[2].to_state == CabState.IDLE

    def test_get_demand_by_city(self):
        """Test demand analysis by city."""
        # Register cabs in different cities
        cab1 = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        cab2 = self.cab_service.register_cab("MH-01", "Model", self.mumbai.id)

        base_time = datetime.now()

        # Create bookings
        booking1 = self.booking_service.book_cab(self.delhi.id, base_time)
        booking2 = self.booking_service.book_cab(self.mumbai.id, base_time)

        # Complete trips to free cabs
        self.booking_service.complete_trip(booking1.id)
        self.booking_service.complete_trip(booking2.id)

        # Create more bookings in Delhi
        booking3 = self.booking_service.book_cab(self.delhi.id, base_time)

        # Analyze demand
        demand = self.analytics_service.get_demand_by_city(
            base_time - timedelta(hours=1), base_time + timedelta(hours=1)
        )

        assert demand[self.delhi.id] == 2
        assert demand[self.mumbai.id] == 1

    def test_get_demand_by_hour(self):
        """Test demand analysis by hour."""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        # Create bookings at different hours
        base_time = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)

        booking1 = self.booking_service.book_cab(self.delhi.id, base_time)
        self.booking_service.complete_trip(booking1.id)

        booking2 = self.booking_service.book_cab(
            self.delhi.id, base_time.replace(hour=14)
        )

        hourly_demand = self.analytics_service.get_demand_by_hour(city_id=self.delhi.id)

        assert hourly_demand[10] == 1
        assert hourly_demand[14] == 1

    def test_get_peak_demand_times(self):
        """Test identifying peak demand times."""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        base_time = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)

        # Create multiple bookings at hour 10
        for i in range(3):
            booking = self.booking_service.book_cab(self.delhi.id, base_time)
            self.booking_service.complete_trip(booking.id)

        # Create one booking at hour 14
        booking = self.booking_service.book_cab(
            self.delhi.id, base_time.replace(hour=14)
        )

        peak_times = self.analytics_service.get_peak_demand_times(self.delhi.id)

        # Hour 10 should be peak with 3 bookings
        assert peak_times[0][0] == 10
        assert peak_times[0][1] == 3
