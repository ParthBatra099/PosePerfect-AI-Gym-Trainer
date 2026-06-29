"""
Configuration module for Pose Perfect application.
Centralizes all constants, thresholds, and color definitions.
"""
import cv2


class Config:
    """Application configuration and constants."""
    
    # Window settings
    WINDOW_NAME = "Pose Perfect | AI Gym Trainer"
    
    # Camera settings
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    CAMERA_FPS = 30
    
    # Font settings
    FONT = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE = 0.7
    FONT_SCALE_LARGE = 1.0
    
    # Bicep Curl thresholds
    BICEP_UP_THRESHOLD = 160.0
    BICEP_DOWN_THRESHOLD = 60.0
    
    # Push-Up thresholds
    PUSHUP_UP_THRESHOLD = 160.0
    PUSHUP_DOWN_THRESHOLD = 90.0
    BODY_ALIGNMENT_THRESHOLD = 160.0
    
    # Feedback thresholds
    PERFECT_FORM = 160.0
    GOOD_FORM = 100.0
    
    # Colors (BGR format)
    GREEN = (0, 255, 0)
    YELLOW = (0, 255, 255)
    RED = (0, 0, 255)
    WHITE = (255, 255, 255)
    BLUE = (255, 0, 0)
    CYAN = (255, 255, 0)
    PURPLE = (255, 0, 255)
    ORANGE = (0, 165, 255)
    
    # Sound settings
    BEEP_COOLDOWN = 2.0
    
    # Confidence thresholds
    MIN_DETECTION_CONFIDENCE = 0.5
    MIN_TRACKING_CONFIDENCE = 0.5
    MIN_VISIBILITY = 0.5
    
    # Display settings
    GOOD_REP_DISPLAY_TIME = 1.0
    
    # UI dimensions
    UI_OVERLAY_TOP_LEFT = (10, 10)
    UI_OVERLAY_BOTTOM_RIGHT = (400, 380)
    
    # AI Model
    AI_MODEL_NAME = "BlazePose (MediaPipe)"