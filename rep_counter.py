"""
Repetition Counter Module
Implements a state machine to accurately count bicep curl repetitions.
"""
import time
from typing import Optional, Dict, List
from config import Config
from base_exercise_counter import BaseExerciseCounter


class RepCounter(BaseExerciseCounter):
    """
    Counts bicep curl repetitions using a state machine.
    Implements standard interface for all exercise counters.
    """
    
    def __init__(self) -> None:
        """Initialize the rep counter with default values."""
        self._count: int = 0
        self._total_attempts: int = 0
        self._state: str = "START"
        self._last_angle: Optional[float] = None
        self._last_rep_good: bool = False
        self._max_angle_reached: float = 0.0
        self._min_angle_reached: float = 180.0
        self._should_alert_flag: bool = False
        self._rep_data: List[Dict] = []
        
        # Thresholds from config
        self.UP_THRESHOLD = Config.BICEP_UP_THRESHOLD
        self.DOWN_THRESHOLD = Config.BICEP_DOWN_THRESHOLD
        
        # Cooldown
        self.cooldown_time: float = 0.3
        self.last_state_change: float = time.perf_counter()
    
    def update(self, angle: float) -> None:
        """Update the rep counter with a new angle measurement."""
        if angle is None:
            return
        
        current_time = time.perf_counter()
        
        if current_time - self.last_state_change < self.cooldown_time:
            return
        
        # Track min/max angles
        if angle > self._max_angle_reached:
            self._max_angle_reached = angle
        if angle < self._min_angle_reached:
            self._min_angle_reached = angle
        
        # State machine logic
        if self._state == "START":
            if angle > self.UP_THRESHOLD:
                self._state = "UP"
                self.last_state_change = current_time
                self._max_angle_reached = angle
                self._min_angle_reached = angle
        
        elif self._state == "UP":
            if angle < self.DOWN_THRESHOLD:
                self._state = "DOWN"
                self.last_state_change = current_time
        
        elif self._state == "DOWN":
            if angle > self.UP_THRESHOLD:
                good_rep = (self._max_angle_reached > self.UP_THRESHOLD and 
                           self._min_angle_reached < self.DOWN_THRESHOLD)
                
                self._total_attempts += 1
                
                if good_rep:
                    self._count += 1
                    self._last_rep_good = True
                    self._should_alert_flag = False
                else:
                    self._should_alert_flag = True
                    self._last_rep_good = False
                
                self._rep_data.append({
                    'rep_number': self._total_attempts,
                    'max_angle': self._max_angle_reached,
                    'min_angle': self._min_angle_reached,
                    'good': good_rep
                })
                
                self._state = "UP"
                self.last_state_change = current_time
                self._max_angle_reached = angle
                self._min_angle_reached = angle
    
    def reset(self) -> None:
        """Reset the counter to initial state."""
        self._count = 0
        self._total_attempts = 0
        self._state = "START"
        self._last_angle = None
        self._last_rep_good = False
        self._max_angle_reached = 0.0
        self._min_angle_reached = 180.0
        self._should_alert_flag = False
        self._rep_data = []
    
    def get_stage(self) -> str:
        """Return the current stage."""
        if self._state == "START":
            return "--"
        elif self._state == "UP":
            return "UP"
        else:
            return "DOWN"
    
    def get_count(self) -> int:
        """Return the current rep count."""
        return self._count
    
    def should_alert(self) -> bool:
        """Check if an alert should be triggered."""
        return self._should_alert_flag
    
    def reset_alert(self) -> None:
        """Reset the alert flag."""
        self._should_alert_flag = False
    
    def get_statistics(self) -> Dict[str, float]:
        """Get detailed statistics for the workout."""
        if not self._rep_data:
            return {}
        
        good_reps = sum(1 for r in self._rep_data if r.get('good', False))
        bad_reps = len(self._rep_data) - good_reps
        
        max_angles = [r['max_angle'] for r in self._rep_data if r['max_angle'] > 0]
        min_angles = [r['min_angle'] for r in self._rep_data if r['min_angle'] < 180]
        
        stats = {
            'total_reps': float(self._count),
            'total_attempts': float(self._total_attempts),
            'good_reps': float(good_reps),
            'bad_reps': float(bad_reps),
            'accuracy': (self._count / self._total_attempts * 100) if self._total_attempts > 0 else 0.0,
        }
        
        if max_angles:
            stats['avg_max_angle'] = sum(max_angles) / len(max_angles)
        if min_angles:
            stats['avg_min_angle'] = sum(min_angles) / len(min_angles)
        
        return stats
    
    @property
    def total_attempts(self) -> int:
        return self._total_attempts
    
    @property
    def last_rep_good(self) -> bool:
        return self._last_rep_good
    
    @property
    def max_angle_reached(self) -> float:
        return self._max_angle_reached
    
    @property
    def min_angle_reached(self) -> float:
        return self._min_angle_reached