"""
Angle Calculation Utilities
Provides mathematical functions for computing angles between three points
using vector mathematics.
"""
import math
from typing import Tuple, Optional
import numpy as np
import cv2
from config import Config


def calculate_angle(a: Tuple[float, float], 
                   b: Tuple[float, float], 
                   c: Tuple[float, float]) -> float:
    """
    Calculate the angle at point B formed by points A, B, and C.
    
    Args:
        a: Coordinates of point A - (x, y)
        b: Coordinates of point B - (x, y)
        c: Coordinates of point C - (x, y)
        
    Returns:
        Angle in degrees (0-180°)
    """
    try:
        a = np.array(a, dtype=np.float64)
        b = np.array(b, dtype=np.float64)
        c = np.array(c, dtype=np.float64)
        
        ba = a - b
        bc = c - b
        
        dot_product = np.dot(ba, bc)
        ba_magnitude = np.linalg.norm(ba)
        bc_magnitude = np.linalg.norm(bc)
        
        if ba_magnitude < 1e-6 or bc_magnitude < 1e-6:
            return 0.0
        
        cos_angle = dot_product / (ba_magnitude * bc_magnitude)
        cos_angle = max(-1.0, min(1.0, cos_angle))
        
        angle_rad = math.acos(cos_angle)
        angle_deg = math.degrees(angle_rad)
        
        return angle_deg
        
    except (ValueError, ZeroDivisionError, IndexError):
        return 0.0


def calculate_body_alignment(shoulder: Tuple[float, float],
                            hip: Tuple[float, float],
                            knee: Tuple[float, float]) -> float:
    """
    Calculate body alignment angle for posture validation.
    Uses shoulder, hip, and knee points.
    Ideal: 180° (perfect straight line)
    Acceptable: > 160°
    
    Args:
        shoulder: Shoulder position (x, y)
        hip: Hip position (x, y)
        knee: Knee position (x, y)
        
    Returns:
        Body alignment angle in degrees (0-180°)
    """
    return calculate_angle(shoulder, hip, knee)


def get_angle_color(angle: Optional[float]) -> Tuple[int, int, int]:
    """
    Get color based on angle for the angle display.
    
    Args:
        angle: Current angle in degrees
        
    Returns:
        Color tuple in BGR format
    """
    if angle is None:
        return Config.WHITE
    
    if angle > Config.PERFECT_FORM:
        return Config.GREEN
    elif angle > Config.GOOD_FORM:
        return Config.YELLOW
    else:
        return Config.RED


def calculate_progress(angle: Optional[float], exercise_type: str = "bicep_curl") -> float:
    """
    Calculate progress based on exercise type.
    
    Args:
        angle: Current angle in degrees
        exercise_type: Type of exercise ('bicep_curl' or 'push_up')
        
    Returns:
        Progress value between 0 and 1
    """
    if angle is None:
        return 0.0
    
    if exercise_type == "push_up":
        min_angle = Config.PUSHUP_DOWN_THRESHOLD
        max_angle = Config.PUSHUP_UP_THRESHOLD
    else:  # bicep_curl
        min_angle = Config.BICEP_DOWN_THRESHOLD
        max_angle = Config.BICEP_UP_THRESHOLD
    
    progress = (angle - min_angle) / (max_angle - min_angle)
    return max(0.0, min(1.0, progress))


def draw_angle_arc(frame: cv2.Mat, center: Tuple[float, float],
                   angle: float, radius: int = 40) -> None:
    """
    Draw an arc at the specified center showing the current angle.
    
    Args:
        frame: Image frame to draw on
        center: Center point for the arc
        angle: Current angle in degrees
        radius: Radius of the arc
    """
    if angle is None or angle <= 0:
        return
    
    start_deg = 0
    end_deg = angle
    
    arc_color = get_angle_color(angle)
    cv2.ellipse(frame, center, (radius, radius), 0, start_deg, end_deg,
               arc_color, 3)
    
    mid_angle = math.radians(angle / 2)
    text_x = int(center[0] + (radius + 20) * math.cos(mid_angle))
    text_y = int(center[1] - (radius + 20) * math.sin(mid_angle))
    cv2.putText(frame, f"{int(angle)}°", (text_x - 15, text_y + 5),
               Config.FONT, 0.6, arc_color, 2)