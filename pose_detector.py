"""
Pose Detector Module
Handles MediaPipe pose estimation and landmark extraction.
MediaPipe uses a pretrained deep learning model (BlazePose) internally
for real-time human pose estimation.
"""
import cv2
import mediapipe as mp
from typing import List, Optional, Tuple, Dict
import numpy as np
from config import Config


class PoseDetector:
    """
    Wrapper class for MediaPipe Pose detection.
    Provides methods to detect human pose and extract landmark coordinates.
    """
    
    def __init__(self, 
                 min_detection_confidence: float = Config.MIN_DETECTION_CONFIDENCE,
                 min_tracking_confidence: float = Config.MIN_TRACKING_CONFIDENCE) -> None:
        """
        Initialize the MediaPipe Pose solution.
        
        Args:
            min_detection_confidence: Minimum confidence for person detection
            min_tracking_confidence: Minimum confidence for landmark tracking
        """
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Landmark indices for key joints
        # Right side
        self.RIGHT_SHOULDER = 12
        self.RIGHT_ELBOW = 14
        self.RIGHT_WRIST = 16
        self.RIGHT_HIP = 24
        self.RIGHT_KNEE = 26
        self.RIGHT_ANKLE = 28
        
        # Left side
        self.LEFT_SHOULDER = 11
        self.LEFT_ELBOW = 13
        self.LEFT_WRIST = 15
        self.LEFT_HIP = 23
        self.LEFT_KNEE = 25
        self.LEFT_ANKLE = 27
    
    def detect_pose(self, frame: np.ndarray) -> Optional[List]:
        """
        Detect human pose in the given frame and return landmarks.
        
        Args:
            frame: Input image in BGR format
            
        Returns:
            List of landmarks if person detected, None otherwise
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        
        results = self.pose.process(rgb_frame)
        
        rgb_frame.flags.writeable = True
        
        if not results.pose_landmarks:
            return None
        
        return results.pose_landmarks.landmark
    
    def get_joint_coordinates(self, landmarks: List, 
                             joint_index: int, 
                             frame_shape: Tuple[int, int]) -> Tuple[int, int]:
        """
        Extract pixel coordinates for a specific joint.
        
        Args:
            landmarks: List of MediaPipe landmarks
            joint_index: Index of the joint to extract
            frame_shape: (height, width) of the frame
            
        Returns:
            Tuple of (x, y) pixel coordinates
        """
        if not landmarks or len(landmarks) <= joint_index:
            return (0, 0)
        
        h, w = frame_shape
        landmark = landmarks[joint_index]
        return (int(landmark.x * w), int(landmark.y * h))
    
    def get_best_arm(self, landmarks: List, frame_shape: Tuple[int, int]) -> Dict:
        """
        Determine which arm is better visible and return its landmarks.
        
        Args:
            landmarks: List of MediaPipe landmarks
            frame_shape: (height, width) of the frame
            
        Returns:
            Dictionary containing arm type, shoulder, elbow, wrist, and confidence
        """
        h, w = frame_shape
        
        # Get right arm landmarks
        right_shoulder = landmarks[self.RIGHT_SHOULDER]
        right_elbow = landmarks[self.RIGHT_ELBOW]
        right_wrist = landmarks[self.RIGHT_WRIST]
        
        # Get left arm landmarks
        left_shoulder = landmarks[self.LEFT_SHOULDER]
        left_elbow = landmarks[self.LEFT_ELBOW]
        left_wrist = landmarks[self.LEFT_WRIST]
        
        # Calculate visibility scores
        right_visibility = (right_shoulder.visibility + right_elbow.visibility + right_wrist.visibility) / 3
        left_visibility = (left_shoulder.visibility + left_elbow.visibility + left_wrist.visibility) / 3
        
        # Also check if the arm is actually in frame (not at extreme edges)
        right_in_frame = (
            right_shoulder.x > 0.1 and right_shoulder.x < 0.9 and
            right_elbow.x > 0.1 and right_elbow.x < 0.9 and
            right_wrist.x > 0.1 and right_wrist.x < 0.9
        )
        left_in_frame = (
            left_shoulder.x > 0.1 and left_shoulder.x < 0.9 and
            left_elbow.x > 0.1 and left_elbow.x < 0.9 and
            left_wrist.x > 0.1 and left_wrist.x < 0.9
        )
        
        # Choose the arm with better visibility
        if right_visibility > left_visibility and right_visibility > 0.3 and right_in_frame:
            return {
                'arm': 'right',
                'shoulder': (int(right_shoulder.x * w), int(right_shoulder.y * h)),
                'elbow': (int(right_elbow.x * w), int(right_elbow.y * h)),
                'wrist': (int(right_wrist.x * w), int(right_wrist.y * h)),
                'confidence': right_visibility,
                'shoulder_idx': self.RIGHT_SHOULDER,
                'elbow_idx': self.RIGHT_ELBOW,
                'wrist_idx': self.RIGHT_WRIST
            }
        elif left_visibility > 0.3 and left_in_frame:
            return {
                'arm': 'left',
                'shoulder': (int(left_shoulder.x * w), int(left_shoulder.y * h)),
                'elbow': (int(left_elbow.x * w), int(left_elbow.y * h)),
                'wrist': (int(left_wrist.x * w), int(left_wrist.y * h)),
                'confidence': left_visibility,
                'shoulder_idx': self.LEFT_SHOULDER,
                'elbow_idx': self.LEFT_ELBOW,
                'wrist_idx': self.LEFT_WRIST
            }
        
        return None
    
    def get_full_body_landmarks(self, landmarks: List, frame_shape: Tuple[int, int]) -> Dict:
        """
        Get full body landmarks for form validation.
        Returns the side with better visibility.
        
        Args:
            landmarks: List of MediaPipe landmarks
            frame_shape: (height, width) of the frame
            
        Returns:
            Dictionary containing all body landmarks
        """
        h, w = frame_shape
        
        # Get right side landmarks
        right_shoulder = landmarks[self.RIGHT_SHOULDER]
        right_hip = landmarks[self.RIGHT_HIP]
        right_knee = landmarks[self.RIGHT_KNEE]
        right_ankle = landmarks[self.RIGHT_ANKLE]
        
        # Get left side landmarks
        left_shoulder = landmarks[self.LEFT_SHOULDER]
        left_hip = landmarks[self.LEFT_HIP]
        left_knee = landmarks[self.LEFT_KNEE]
        left_ankle = landmarks[self.LEFT_ANKLE]
        
        # Calculate visibility scores
        right_visibility = (right_shoulder.visibility + right_hip.visibility + 
                           right_knee.visibility + right_ankle.visibility) / 4
        left_visibility = (left_shoulder.visibility + left_hip.visibility + 
                          left_knee.visibility + left_ankle.visibility) / 4
        
        # Use the side with better visibility
        if right_visibility > left_visibility and right_visibility > 0.3:
            return {
                'side': 'right',
                'shoulder': (int(right_shoulder.x * w), int(right_shoulder.y * h)),
                'hip': (int(right_hip.x * w), int(right_hip.y * h)),
                'knee': (int(right_knee.x * w), int(right_knee.y * h)),
                'ankle': (int(right_ankle.x * w), int(right_ankle.y * h)),
                'confidence': right_visibility,
                'shoulder_idx': self.RIGHT_SHOULDER,
                'hip_idx': self.RIGHT_HIP,
                'knee_idx': self.RIGHT_KNEE,
                'ankle_idx': self.RIGHT_ANKLE
            }
        elif left_visibility > 0.3:
            return {
                'side': 'left',
                'shoulder': (int(left_shoulder.x * w), int(left_shoulder.y * h)),
                'hip': (int(left_hip.x * w), int(left_hip.y * h)),
                'knee': (int(left_knee.x * w), int(left_knee.y * h)),
                'ankle': (int(left_ankle.x * w), int(left_ankle.y * h)),
                'confidence': left_visibility,
                'shoulder_idx': self.LEFT_SHOULDER,
                'hip_idx': self.LEFT_HIP,
                'knee_idx': self.LEFT_KNEE,
                'ankle_idx': self.LEFT_ANKLE
            }
        
        return None