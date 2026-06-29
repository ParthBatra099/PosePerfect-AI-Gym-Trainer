"""
Base Exercise Counter Module
Defines the interface that all exercise counters must implement.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, List


class BaseExerciseCounter(ABC):
    """
    Abstract base class for all exercise counters.
    Defines the standard interface that all counters must implement.
    """
    
    @abstractmethod
    def update(self, angle: float) -> None:
        """Update the counter with a new angle measurement."""
        pass
    
    @abstractmethod
    def reset(self) -> None:
        """Reset the counter to initial state."""
        pass
    
    @abstractmethod
    def get_stage(self) -> str:
        """Return the current stage (UP/DOWN/--)."""
        pass
    
    @abstractmethod
    def get_count(self) -> int:
        """Return the current rep count."""
        pass
    
    @abstractmethod
    def should_alert(self) -> bool:
        """Check if an alert should be triggered."""
        pass
    
    @abstractmethod
    def reset_alert(self) -> None:
        """Reset the alert flag."""
        pass
    
    @abstractmethod
    def get_statistics(self) -> Dict[str, float]:
        """Get detailed statistics for the workout."""
        pass
    
    @property
    @abstractmethod
    def total_attempts(self) -> int:
        """Get total attempts."""
        pass
    
    @property
    @abstractmethod
    def last_rep_good(self) -> bool:
        """Check if the last rep was good."""
        pass
    
    @property
    @abstractmethod
    def max_angle_reached(self) -> float:
        """Get the maximum angle reached."""
        pass
    
    @property
    @abstractmethod
    def min_angle_reached(self) -> float:
        """Get the minimum angle reached."""
        pass