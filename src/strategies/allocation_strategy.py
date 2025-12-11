"""
Abstract base class for cab allocation strategies.

Defines the interface that all allocation strategies must implement.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from src.models.cab import Cab


class AllocationStrategy(ABC):
    """
    Abstract base class for cab allocation strategies.

    This enables the Strategy pattern, allowing different allocation
    algorithms to be plugged in without changing the booking service.

    Examples of strategies:
        - IdleTimeStrategy: Assign longest idle cab
        - ProximityStrategy: Assign nearest cab (GPS-based)
        - RatingStrategy: Assign highest-rated cab
        - HybridStrategy: Multi-criteria optimization
    """

    @abstractmethod
    def select_cab(
        self,
        available_cabs: List[Cab],
        city_id: str,
        timestamp: datetime
    ) -> Optional[Cab]:
        """
        Select a cab from available options.

        Args:
            available_cabs: List of IDLE cabs in the requested city
            city_id: City where booking is requested
            timestamp: Current time for calculations

        Returns:
            Selected Cab instance, or None if no suitable cab found
        """
        pass
