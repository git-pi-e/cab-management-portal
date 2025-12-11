"""
Idle Time Strategy for cab allocation.

Implements the "longest idle first" allocation algorithm with random tiebreaker.
"""

import random
from datetime import datetime
from typing import List, Optional
from src.models.cab import Cab
from src.strategies.allocation_strategy import AllocationStrategy


class IdleTimeStrategy(AllocationStrategy):
    """
    Allocation strategy that assigns the cab which has been idle longest.

    Algorithm:
        1. Calculate idle duration for each available cab
        2. Sort by idle duration (descending)
        3. If multiple cabs have same max idle time, randomly select one
        4. Return selected cab

    Time Complexity: O(n log n) where n = number of available cabs
    Space Complexity: O(n) for sorting
    """

    def select_cab(
        self,
        available_cabs: List[Cab],
        city_id: str,
        timestamp: datetime
    ) -> Optional[Cab]:
        """
        Select the cab that has been idle the longest.

        Args:
            available_cabs: List of IDLE cabs in the requested city
            city_id: City where booking is requested (not used in this strategy)
            timestamp: Current time for idle duration calculation

        Returns:
            Cab with longest idle time, or None if no cabs available
        """
        if not available_cabs:
            return None

        # Calculate idle duration for each cab
        cab_idle_times = []
        for cab in available_cabs:
            idle_duration = cab.get_idle_duration(timestamp)
            cab_idle_times.append((cab, idle_duration))

        # Sort by idle duration (descending - longest idle first)
        cab_idle_times.sort(key=lambda x: x[1], reverse=True)

        # Get maximum idle time
        max_idle_time = cab_idle_times[0][1]

        # Find all cabs with maximum idle time (for tiebreaker)
        longest_idle_cabs = [
            cab for cab, idle_time in cab_idle_times
            if idle_time == max_idle_time
        ]

        # Random selection if multiple cabs have same idle time
        selected_cab = random.choice(longest_idle_cabs)

        return selected_cab
