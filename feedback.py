"""
Feedback Module
Provides real-time feedback based on exercise type and form.
"""
import time
from typing import Tuple, Optional, List
import threading
import os
from config import Config

try:
    from playsound import playsound
    USE_PLAYSOUND = True
except ImportError:
    USE_PLAYSOUND = False
    try:
        import winsound
    except ImportError:
        pass


def get_bicep_feedback(angle: float) -> Tuple[str, Tuple[int, int, int]]:
    """Get feedback for bicep curls."""
    if angle > Config.PERFECT_FORM:
        return "PERFECT ✅", Config.GREEN
    elif angle > Config.GOOD_FORM:
        return "ALMOST ⚠️", Config.YELLOW
    else:
        return "EXTEND MORE ❌", Config.RED


def get_pushup_feedback(angle: float, body_angle: Optional[float] = None, 
                       warnings: Optional[List[str]] = None) -> Tuple[str, Tuple[int, int, int]]:
    """
    Get feedback for push-ups with full body tracking.
    
    Args:
        angle: Elbow angle in degrees
        body_angle: Body alignment angle in degrees
        warnings: List of form warnings
        
    Returns:
        Tuple of (feedback_message, color)
    """
    # Check body alignment first
    if body_angle is not None and body_angle < Config.BODY_ALIGNMENT_THRESHOLD:
        return "KEEP BODY STRAIGHT ⚠️", Config.RED
    
    # Check if there are specific warnings
    if warnings:
        for warning in warnings:
            if "straight" in warning.lower():
                return "KEEP BODY STRAIGHT ⚠️", Config.RED
            if "lower" in warning.lower():
                return "GO LOWER ⬇️", Config.YELLOW
    
    # Check elbow angle
    if angle > Config.PUSHUP_UP_THRESHOLD:
        return "PERFECT PUSH-UP ✅", Config.GREEN
    elif angle > Config.PUSHUP_DOWN_THRESHOLD:
        return "GO LOWER ⬇️", Config.YELLOW
    else:
        return "LOCK ARMS 🔒", Config.CYAN


def get_feedback(angle: float, exercise_type: str = "bicep_curl", 
                body_angle: Optional[float] = None,
                warnings: Optional[List[str]] = None) -> Tuple[str, Tuple[int, int, int]]:
    """
    Get feedback based on exercise type.
    
    Args:
        angle: Elbow angle in degrees
        exercise_type: Type of exercise ('bicep_curl' or 'push_up')
        body_angle: Body alignment angle for push-ups
        warnings: List of form warnings for push-ups
        
    Returns:
        Tuple of (feedback_message, color)
    """
    if angle is None or angle < 0:
        return "Detecting...", Config.WHITE
    
    if exercise_type == "push_up":
        return get_pushup_feedback(angle, body_angle, warnings)
    else:
        return get_bicep_feedback(angle)


class SoundFeedback:
    """
    Manages sound feedback with cooldown to prevent continuous beeping.
    """
    
    def __init__(self, cooldown_seconds: float = Config.BEEP_COOLDOWN) -> None:
        self.cooldown_seconds = cooldown_seconds
        self.last_beep_time: float = 0.0
    
    def play_beep(self) -> None:
        """Play beep sound if cooldown has elapsed."""
        current_time = time.perf_counter()
        if current_time - self.last_beep_time >= self.cooldown_seconds:
            self.last_beep_time = current_time
            threading.Thread(target=self._play_sound, daemon=True).start()
    
    def _play_sound(self) -> None:
        """Internal method to play the beep sound."""
        try:
            if USE_PLAYSOUND:
                beep_path = os.path.join(os.path.dirname(__file__), "assets", "beep.wav")
                if os.path.exists(beep_path):
                    playsound(beep_path)
                else:
                    import winsound
                    winsound.Beep(440, 200)
            else:
                import winsound
                winsound.Beep(440, 200)
        except Exception:
            pass