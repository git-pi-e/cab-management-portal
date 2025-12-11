"""
Analytics service for generating insights and metrics.

Provides bonus features: idle time calculation, cab history, and demand analysis.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict
from src.models.state_transition import StateTransition
from src.enums.cab_state import CabState
from src.repositories.cab_repository import CabRepository
from src.repositories.booking_repository import BookingRepository


class AnalyticsService:
    """
    Service layer for analytics and insights.

    Provides:
        - Idle time calculation for cabs
        - Complete cab state history
        - Demand analysis by city
        - Peak demand time identification
    """

    def __init__(
        self, cab_repository: CabRepository, booking_repository: BookingRepository
    ):
        """
        Initialize AnalyticsService.

        Args:
            cab_repository: Repository for cab data
            booking_repository: Repository for booking data
        """
        self.cab_repo = cab_repository
        self.booking_repo = booking_repository

    def get_idle_time(
        self, cab_id: str, start_time: datetime, end_time: datetime
    ) -> float:
        """
        Calculate total idle time for a cab in a given duration.

        Iterates through state history and sums up time spent in IDLE state.

        Args:
            cab_id: Unique cab identifier
            start_time: Start of time window
            end_time: End of time window

        Returns:
            Total idle time in minutes

        Raises:
            ValueError: If cab not found or invalid time range
        """
        if start_time >= end_time:
            raise ValueError("start_time must be before end_time")

        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        total_idle_minutes = 0.0
        state_history = cab.state_history

        # Iterate through state transitions
        for i in range(len(state_history)):
            transition = state_history[i]

            # Only count IDLE states
            if transition.to_state != CabState.IDLE:
                continue

            # Determine when this IDLE period started
            idle_start = max(transition.timestamp, start_time)

            # Determine when this IDLE period ended
            if i + 1 < len(state_history):
                # Next transition marks end of IDLE
                next_transition = state_history[i + 1]
                idle_end = next_transition.timestamp
            else:
                # Last transition - cab might still be in this state
                # Use end_time as the boundary for calculation
                idle_end = end_time

            # Clip to time window
            idle_end = min(idle_end, end_time)

            # Only count if there's overlap with our time window
            if idle_end > idle_start and idle_start < end_time:
                duration = idle_end - idle_start
                total_idle_minutes += duration.total_seconds() / 60

        return total_idle_minutes

    def get_cab_history(self, cab_id: str) -> List[StateTransition]:
        """
        Get complete state transition history for a cab.

        Args:
            cab_id: Unique cab identifier

        Returns:
            List of StateTransition objects in chronological order

        Raises:
            ValueError: If cab not found
        """
        cab = self.cab_repo.get_by_id(cab_id)
        if not cab:
            raise ValueError(f"Cab with ID {cab_id} not found")

        return cab.state_history.copy()

    def get_demand_by_city(
        self, start_time: datetime, end_time: datetime
    ) -> Dict[str, int]:
        """
        Analyze booking demand by city in a time range.

        Args:
            start_time: Start of analysis period
            end_time: End of analysis period

        Returns:
            Dictionary mapping city_id to booking count
        """
        bookings = self.booking_repo.get_by_time_range(start_time, end_time)

        demand = defaultdict(int)
        for booking in bookings:
            demand[booking.city_id] += 1

        return dict(demand)

    def get_demand_by_hour(
        self,
        city_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[int, int]:
        """
        Analyze booking demand by hour of day.

        Args:
            city_id: Optional city filter
            start_time: Optional start of analysis period
            end_time: Optional end of analysis period

        Returns:
            Dictionary mapping hour (0-23) to booking count
        """
        # Get bookings
        if start_time and end_time:
            bookings = self.booking_repo.get_by_time_range(start_time, end_time)
        else:
            bookings = self.booking_repo.get_history()

        # Filter by city if specified
        if city_id:
            bookings = [b for b in bookings if b.city_id == city_id]

        # Count by hour
        hourly_demand = defaultdict(int)
        for booking in bookings:
            hour = booking.booking_time.hour
            hourly_demand[hour] += 1

        return dict(hourly_demand)

    def get_peak_demand_times(
        self,
        city_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[tuple]:
        """
        Identify peak demand hours.

        Args:
            city_id: Optional city filter
            start_time: Optional start of analysis period
            end_time: Optional end of analysis period

        Returns:
            List of (hour, count) tuples sorted by count (descending)
        """
        hourly_demand = self.get_demand_by_hour(city_id, start_time, end_time)

        # Sort by demand (descending)
        peak_times = sorted(hourly_demand.items(), key=lambda x: x[1], reverse=True)

        return peak_times

    def get_city_demand_summary(
        self, start_time: datetime, end_time: datetime
    ) -> Dict[str, Dict[str, any]]:
        """
        Get comprehensive demand summary for all cities.

        Args:
            start_time: Start of analysis period
            end_time: End of analysis period

        Returns:
            Dictionary with city demand statistics
        """
        demand_by_city = self.get_demand_by_city(start_time, end_time)

        summary = {}
        for city_id, count in demand_by_city.items():
            peak_times = self.get_peak_demand_times(city_id, start_time, end_time)
            peak_hour = peak_times[0][0] if peak_times else None

            summary[city_id] = {
                "total_bookings": count,
                "peak_hour": peak_hour,
                "peak_hour_bookings": peak_times[0][1] if peak_times else 0,
            }

        return summary
