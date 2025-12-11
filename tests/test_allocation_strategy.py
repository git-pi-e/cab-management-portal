"""
Unit tests for IdleTimeStrategy.

Tests the allocation algorithm for selecting longest idle cab.
"""

import pytest
from datetime import datetime, timedelta
from src.models.cab import Cab
from src.models.city import City
from src.enums.cab_state import CabState
from src.strategies.idle_time_strategy import IdleTimeStrategy


class TestIdleTimeStrategy:
    """Test suite for IdleTimeStrategy"""

    def setup_method(self):
        """Set up test fixtures before each test"""
        self.strategy = IdleTimeStrategy()
        self.city = City("city-1", "Delhi")
        self.current_time = datetime.now()

    def test_select_cab_single_cab(self):
        """Test selection with single available cab"""
        cab = Cab("cab-1", "DL-01", "Model", self.city)

        selected = self.strategy.select_cab([cab], self.city.id, self.current_time)

        assert selected == cab

    def test_select_cab_empty_list(self):
        """Test selection with no available cabs"""
        selected = self.strategy.select_cab([], self.city.id, self.current_time)

        assert selected is None

    def test_select_cab_longest_idle(self):
        """Test that longest idle cab is selected"""
        # Create cabs with different idle times
        cab1 = Cab(
            "cab-1", "DL-01", "Model1", self.city,
            registered_at=self.current_time - timedelta(hours=2)
        )
        cab2 = Cab(
            "cab-2", "DL-02", "Model2", self.city,
            registered_at=self.current_time - timedelta(hours=1)
        )
        cab3 = Cab(
            "cab-3", "DL-03", "Model3", self.city,
            registered_at=self.current_time - timedelta(minutes=30)
        )

        selected = self.strategy.select_cab(
            [cab1, cab2, cab3],
            self.city.id,
            self.current_time
        )

        # cab1 has been idle longest
        assert selected == cab1

    def test_select_cab_random_tiebreaker(self):
        """Test random selection when multiple cabs have same idle time"""
        # Create cabs with same idle time
        same_time = self.current_time - timedelta(hours=1)
        cab1 = Cab("cab-1", "DL-01", "Model1", self.city, registered_at=same_time)
        cab2 = Cab("cab-2", "DL-02", "Model2", self.city, registered_at=same_time)
        cab3 = Cab("cab-3", "DL-03", "Model3", self.city, registered_at=same_time)

        # Run multiple times to verify randomness
        selections = set()
        for _ in range(20):
            selected = self.strategy.select_cab(
                [cab1, cab2, cab3],
                self.city.id,
                self.current_time
            )
            selections.add(selected.id)

        # Should select from all three cabs (with high probability)
        # At least 2 different cabs should be selected in 20 iterations
        assert len(selections) >= 2

    def test_select_cab_after_state_changes(self):
        """Test selection after cabs have gone through state changes"""
        base_time = self.current_time - timedelta(hours=3)

        # cab1: IDLE for 3 hours
        cab1 = Cab("cab-1", "DL-01", "Model1", self.city, registered_at=base_time)

        # cab2: IDLE for 1 hour (was ON_TRIP for 2 hours)
        cab2 = Cab("cab-2", "DL-02", "Model2", self.city, registered_at=base_time)
        cab2.change_state(CabState.ON_TRIP, base_time + timedelta(hours=1))
        cab2.change_state(CabState.IDLE, self.current_time - timedelta(hours=1))

        selected = self.strategy.select_cab(
            [cab1, cab2],
            self.city.id,
            self.current_time
        )

        # cab1 has been idle longer (3 hours vs 1 hour)
        assert selected == cab1
