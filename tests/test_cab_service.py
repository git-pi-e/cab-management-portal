"""
Unit tests for CabService.

Tests cab registration, state management, city changes, and snapshot operations.
"""

import pytest
from datetime import datetime, timedelta
from src.services.cab_service import CabService
from src.services.city_service import CityService
from src.enums.cab_state import CabState


class TestCabService:
    """Test suite for CabService"""

    def setup_method(self):
        """Set up test fixtures before each test"""
        self.city_service = CityService()
        self.cab_service = CabService(self.city_service.city_repo)

        # Create test cities
        self.delhi = self.city_service.onboard_city("Delhi")
        self.mumbai = self.city_service.onboard_city("Mumbai")

    def test_register_cab_success(self):
        """Test successful cab registration"""
        cab = self.cab_service.register_cab(
            "DL-01-AB-1234", "Toyota Innova", self.delhi.id
        )

        assert cab is not None
        assert cab.registration_number == "DL-01-AB-1234"
        assert cab.model == "Toyota Innova"
        assert cab.current_city.id == self.delhi.id
        assert cab.state == CabState.IDLE

    def test_register_cab_invalid_city(self):
        """Test cab registration with non-existent city"""
        with pytest.raises(ValueError, match="City with ID .* not found"):
            self.cab_service.register_cab(
                "DL-01-AB-1234", "Toyota Innova", "invalid-city-id"
            )

    def test_register_cab_empty_registration(self):
        """Test cab registration with empty registration number"""
        with pytest.raises(ValueError, match="Registration number cannot be empty"):
            self.cab_service.register_cab("", "Toyota Innova", self.delhi.id)

    def test_send_to_maintenance_success(self):
        """Test sending a cab to maintenance"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        updated_cab = self.cab_service.send_to_maintenance(cab.id)

        assert updated_cab.state == CabState.MAINTENANCE
        assert len(updated_cab.state_history) == 2  # IDLE -> MAINTENANCE

    def test_send_to_maintenance_while_on_trip(self):
        """Test that sending cab to maintenance while ON_TRIP fails"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        # Simulate booking (cab goes ON_TRIP)
        from datetime import datetime

        cab.change_state(CabState.ON_TRIP, datetime.now())
        self.cab_service.cab_repo.update(cab)

        with pytest.raises(
            ValueError, match="Cannot send cab to maintenance while ON_TRIP"
        ):
            self.cab_service.send_to_maintenance(cab.id)

    def test_return_from_maintenance_success(self):
        """Test returning a cab from maintenance"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        self.cab_service.send_to_maintenance(cab.id)

        updated_cab = self.cab_service.return_from_maintenance(cab.id)

        assert updated_cab.state == CabState.IDLE
        assert len(updated_cab.state_history) == 3  # IDLE -> MAINTENANCE -> IDLE

    def test_return_from_maintenance_not_in_maintenance(self):
        """Test that returning from maintenance fails if cab not in MAINTENANCE"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        with pytest.raises(ValueError, match="not in MAINTENANCE state"):
            self.cab_service.return_from_maintenance(cab.id)

    def test_change_cab_city_success(self):
        """Test successful city change"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)

        updated_cab = self.cab_service.change_cab_city(cab.id, self.mumbai.id)

        assert updated_cab.current_city.id == self.mumbai.id

    def test_change_cab_city_while_on_trip(self):
        """Test city change fails when cab is ON_TRIP"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        # Simulate cab on trip
        from datetime import datetime

        cab.change_state(CabState.ON_TRIP, datetime.now())
        self.cab_service.cab_repo.update(cab)

        with pytest.raises(
            ValueError, match="Cannot change city while cab is on a trip"
        ):
            self.cab_service.change_cab_city(cab.id, self.mumbai.id)

    def test_get_cab_success(self):
        """Test retrieving a cab by ID"""
        cab = self.cab_service.register_cab("DL-01", "Model", self.delhi.id)
        retrieved = self.cab_service.get_cab(cab.id)

        assert retrieved.id == cab.id
        assert retrieved.registration_number == cab.registration_number

    def test_get_cab_not_found(self):
        """Test retrieving non-existent cab"""
        with pytest.raises(ValueError, match="Cab with ID .* not found"):
            self.cab_service.get_cab("invalid-id")

    def test_get_all_cabs(self):
        """Test retrieving all cabs"""
        cab1 = self.cab_service.register_cab("DL-01", "Model1", self.delhi.id)
        cab2 = self.cab_service.register_cab("DL-02", "Model2", self.mumbai.id)

        all_cabs = self.cab_service.get_all_cabs()

        assert len(all_cabs) == 2
        assert cab1 in all_cabs
        assert cab2 in all_cabs

    def test_load_snapshot(self):
        """Test loading cab snapshot"""
        cab1 = self.cab_service.register_cab("DL-01", "Model1", self.delhi.id)
        cab2 = self.cab_service.register_cab("DL-02", "Model2", self.mumbai.id)

        snapshot = [
            {"cab_id": cab1.id, "state": "on_trip", "city_id": None},
            {"cab_id": cab2.id, "state": "idle", "city_id": self.mumbai.id},
        ]

        self.cab_service.load_snapshot(snapshot)

        updated_cab1 = self.cab_service.get_cab(cab1.id)
        updated_cab2 = self.cab_service.get_cab(cab2.id)

        assert updated_cab1.state == CabState.ON_TRIP
        assert updated_cab2.state == CabState.IDLE

    def test_get_current_snapshot(self):
        """Test getting current snapshot"""
        cab1 = self.cab_service.register_cab("DL-01", "Model1", self.delhi.id)
        cab2 = self.cab_service.register_cab("DL-02", "Model2", self.mumbai.id)
        # Simulate one cab on trip
        from datetime import datetime

        cab1.change_state(CabState.ON_TRIP, datetime.now())
        self.cab_service.cab_repo.update(cab1)

        snapshot = self.cab_service.get_current_snapshot()

        assert len(snapshot) == 2
        assert any(s["cab_id"] == cab1.id and s["state"] == "on_trip" for s in snapshot)
        assert any(s["cab_id"] == cab2.id and s["state"] == "idle" for s in snapshot)
