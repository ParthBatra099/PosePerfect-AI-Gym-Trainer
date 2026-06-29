"""
Exercise Manager Module
Manages exercise selection, switching, and counter delegation.
"""
from enum import Enum
from typing import Dict, Optional, List
from base_exercise_counter import BaseExerciseCounter
from rep_counter import RepCounter
from pushup_counter import PushUpCounter


class ExerciseType(Enum):
    """Supported exercise types."""
    BICEP_CURL = "bicep_curl"
    PUSH_UP = "push_up"


class ExerciseManager:
    """
    Manages the current exercise and delegates to the appropriate counter.
    All counters implement BaseExerciseCounter for clean abstraction.
    """
    
    def __init__(self) -> None:
        """Initialize the exercise manager with default exercise."""
        self.current_exercise: ExerciseType = ExerciseType.BICEP_CURL
        
        # Properly typed dictionary using BaseExerciseCounter
        self.counters: Dict[ExerciseType, BaseExerciseCounter] = {
            ExerciseType.BICEP_CURL: RepCounter(),
            ExerciseType.PUSH_UP: PushUpCounter(),
        }
        
        self.last_rep_good: bool = False
        
        self.exercise_names: Dict[ExerciseType, str] = {
            ExerciseType.BICEP_CURL: "Bicep Curl",
            ExerciseType.PUSH_UP: "Push-Up",
        }
        
        self.exercise_shortcuts: Dict[str, ExerciseType] = {
            '1': ExerciseType.BICEP_CURL,
            '2': ExerciseType.PUSH_UP,
        }
    
    def switch_exercise(self, exercise_type: ExerciseType) -> None:
        """Switch to a different exercise."""
        if exercise_type in self.counters:
            self.current_exercise = exercise_type
            self.last_rep_good = False
    
    def switch_by_key(self, key: str) -> bool:
        """
        Switch exercise based on keyboard shortcut.
        
        Args:
            key: The keyboard key pressed
            
        Returns:
            True if exercise was switched, False otherwise
        """
        if key in self.exercise_shortcuts:
            self.switch_exercise(self.exercise_shortcuts[key])
            return True
        return False
    
    def get_current_counter(self) -> BaseExerciseCounter:
        """Get the counter for the current exercise."""
        return self.counters[self.current_exercise]
    
    def get_current_exercise_name(self) -> str:
        """Get the name of the current exercise."""
        return self.exercise_names[self.current_exercise]
    
    def get_current_exercise_type(self) -> ExerciseType:
        """Get the current exercise type."""
        return self.current_exercise
    
    def get_available_exercises(self) -> List[Dict[str, str]]:
        """Get list of available exercises with their shortcuts."""
        return [
            {
                'key': '1',
                'name': 'Bicep Curl',
                'active': self.current_exercise == ExerciseType.BICEP_CURL
            },
            {
                'key': '2',
                'name': 'Push-Up',
                'active': self.current_exercise == ExerciseType.PUSH_UP
            }
        ]
    
    def update(self, angle: float) -> None:
        """Update the current exercise counter."""
        counter = self.get_current_counter()
        counter.update(angle)
        self.last_rep_good = counter.last_rep_good
    
    def get_stage(self) -> str:
        """Get the current stage."""
        return self.get_current_counter().get_stage()
    
    def get_count(self) -> int:
        """Get the current rep count."""
        return self.get_current_counter().get_count()
    
    def get_total_attempts(self) -> int:
        """Get total attempts."""
        return self.get_current_counter().total_attempts
    
    def reset(self) -> None:
        """Reset the current counter."""
        self.get_current_counter().reset()
        self.last_rep_good = False
    
    def should_alert(self) -> bool:
        """Check if alert should trigger."""
        return self.get_current_counter().should_alert()
    
    def reset_alert(self) -> None:
        """Reset alert flag."""
        self.get_current_counter().reset_alert()
    
    def get_statistics(self) -> Dict[str, float]:
        """Get statistics from the current counter."""
        return self.get_current_counter().get_statistics()