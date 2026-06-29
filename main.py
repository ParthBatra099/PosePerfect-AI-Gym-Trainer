"""
Pose Perfect - AI Gym Trainer
Main application entry point with multi-exercise support.
"""
import cv2
import time
import sys
from typing import Optional, Tuple, List

from pose_detector import PoseDetector
from angle_utils import calculate_angle, calculate_body_alignment, get_angle_color, calculate_progress, draw_angle_arc
from exercise_manager import ExerciseManager, ExerciseType
from feedback import SoundFeedback, get_feedback
from config import Config


class PosePerfectApp:
    """
    Main application class with multi-exercise support.
    """
    
    def __init__(self) -> None:
        """Initialize the application with camera, detector, and UI components."""
        self.cap: Optional[cv2.VideoCapture] = None
        self.detector: PoseDetector = PoseDetector()
        self.exercise_manager: ExerciseManager = ExerciseManager()
        self.sound_feedback: SoundFeedback = SoundFeedback()
        
        # Performance tracking
        self.fps: float = 0.0
        self.frame_count: int = 0
        self.start_time: float = time.perf_counter()
        self.workout_start_time: float = time.perf_counter()
        
        # Good Rep display tracking
        self.good_rep_timestamp: float = 0.0
        
        # Initialize camera
        self._initialize_camera()
    
    def _initialize_camera(self) -> None:
        """Initialize webcam with error handling."""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("ERROR: Could not open webcam.")
            print("Please check if a camera is connected.")
            sys.exit(1)
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, Config.CAMERA_FPS)
    
    def _calculate_fps(self) -> None:
        """Calculate and update FPS counter."""
        self.frame_count += 1
        if self.frame_count % 30 == 0:
            current_time = time.perf_counter()
            elapsed = current_time - self.start_time
            self.fps = 30 / elapsed if elapsed > 0 else 0
            self.start_time = current_time
            self.frame_count = 0
    
    def _format_time(self, seconds: float) -> str:
        """Format time in HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def _draw_progress_bar(self, frame: cv2.Mat, angle: Optional[float], 
                           x: int, y: int, width: int, height: int) -> None:
        """Draw a progress bar showing current extension level."""
        exercise_type = self.exercise_manager.get_current_exercise_type().value
        progress = calculate_progress(angle, exercise_type)
        percentage = int(progress * 100)
        
        cv2.rectangle(frame, (x, y), (x + width, y + height), (50, 50, 50), -1)
        cv2.rectangle(frame, (x, y), (x + width, y + height), (100, 100, 100), 1)
        
        fill_width = int(progress * width)
        if percentage > 80:
            color = Config.GREEN
        elif percentage > 50:
            color = Config.YELLOW
        else:
            color = Config.RED
        
        if fill_width > 0:
            cv2.rectangle(frame, (x, y), (x + fill_width, y + height), color, -1)
        
        cv2.putText(frame, f"{percentage}%", (x + width // 2 - 20, y + height - 3),
                   Config.FONT, 0.5, Config.WHITE, 1)
    
    def _draw_full_body_skeleton(self, frame: cv2.Mat, body_landmarks: dict) -> None:
        """
        Draw full body skeleton for form visualization.
        
        Args:
            frame: Image frame
            body_landmarks: Full body landmarks from get_full_body_landmarks()
        """
        if not body_landmarks:
            return
        
        shoulder = body_landmarks['shoulder']
        hip = body_landmarks['hip']
        knee = body_landmarks['knee']
        ankle = body_landmarks['ankle']
        
        # Draw body line (shoulder to hip to knee to ankle)
        cv2.line(frame, shoulder, hip, Config.PURPLE, 2)
        cv2.line(frame, hip, knee, Config.PURPLE, 2)
        cv2.line(frame, knee, ankle, Config.PURPLE, 2)
        
        # Draw circles for joints
        cv2.circle(frame, shoulder, 6, Config.PURPLE, -1)
        cv2.circle(frame, hip, 6, Config.PURPLE, -1)
        cv2.circle(frame, knee, 6, Config.PURPLE, -1)
        cv2.circle(frame, ankle, 6, Config.PURPLE, -1)
        
        # Labels
        cv2.putText(frame, "Shoulder", (shoulder[0] - 40, shoulder[1] - 15),
                   Config.FONT, 0.4, Config.WHITE, 1)
        cv2.putText(frame, "Hip", (hip[0] - 20, hip[1] - 15),
                   Config.FONT, 0.4, Config.WHITE, 1)
        cv2.putText(frame, "Knee", (knee[0] - 20, knee[1] - 15),
                   Config.FONT, 0.4, Config.WHITE, 1)
        cv2.putText(frame, "Ankle", (ankle[0] - 20, ankle[1] - 15),
                   Config.FONT, 0.4, Config.WHITE, 1)
    
    def _draw_arm_skeleton(self, frame: cv2.Mat, arm_data: dict) -> None:
        """
        Draw arm skeleton.
        
        Args:
            frame: Image frame
            arm_data: Arm data from get_best_arm()
        """
        if not arm_data:
            return
        
        shoulder = arm_data['shoulder']
        elbow = arm_data['elbow']
        wrist = arm_data['wrist']
        
        # Draw arm lines
        cv2.line(frame, shoulder, elbow, Config.CYAN, 3)
        cv2.line(frame, elbow, wrist, Config.CYAN, 3)
        
        # Draw joints
        cv2.circle(frame, shoulder, 8, Config.BLUE, -1)
        cv2.circle(frame, wrist, 8, Config.BLUE, -1)
        cv2.circle(frame, elbow, 14, Config.YELLOW, -1)
        cv2.circle(frame, elbow, 14, (0, 0, 0), 2)
        
        # Labels
        cv2.putText(frame, "Shoulder", (shoulder[0] - 40, shoulder[1] - 15),
                   Config.FONT, 0.5, Config.WHITE, 1)
        cv2.putText(frame, "Elbow", (elbow[0] - 25, elbow[1] - 20),
                   Config.FONT, 0.5, Config.WHITE, 1)
        cv2.putText(frame, "Wrist", (wrist[0] - 25, wrist[1] - 15),
                   Config.FONT, 0.5, Config.WHITE, 1)
    
    def _draw_ui_overlay(self, frame: cv2.Mat, angle: Optional[float], 
                         rep_count: int, total_attempts: int, status: str, stage: str,
                         color: Tuple[int, int, int], confidence: float,
                         max_angle: float, min_angle: float, 
                         body_angle: Optional[float] = None,
                         arm_used: str = "right",
                         warnings: Optional[List[str]] = None) -> None:
        """
        Draw all UI elements on the frame with polished exercise selection.
        """
        h, w = frame.shape[:2]
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (400, 400), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        y_pos = 45
        
        # Header: Exercises
        cv2.putText(frame, "Exercises", (20, y_pos),
                   Config.FONT, 0.6, Config.WHITE, 1)
        y_pos += 30
        
        # Available exercises with active indicator
        available = self.exercise_manager.get_available_exercises()
        for ex in available:
            if ex['active']:
                text = f"  ► {ex['key']}. {ex['name']}"
                cv2.putText(frame, text, (20, y_pos),
                           Config.FONT, Config.FONT_SCALE, Config.CYAN, 2)
            else:
                text = f"     {ex['key']}. {ex['name']}"
                cv2.putText(frame, text, (20, y_pos),
                           Config.FONT, Config.FONT_SCALE, Config.WHITE, 1)
            y_pos += 30
        
        y_pos += 10
        cv2.line(frame, (20, y_pos), (380, y_pos), (100, 100, 100), 1)
        y_pos += 20
        
        # Arm indicator
        arm_text = f"Arm: {arm_used.upper()}"
        cv2.putText(frame, arm_text, (20, y_pos),
                   Config.FONT, 0.5, Config.WHITE, 1)
        y_pos += 30
        
        # Angle display
        angle_text = f"Angle: {int(angle) if angle is not None else '--'}°"
        angle_color = get_angle_color(angle) if angle is not None else Config.WHITE
        cv2.putText(frame, angle_text, (20, y_pos), Config.FONT, Config.FONT_SCALE_LARGE,
                   angle_color, 2)
        y_pos += 40
        
        # Body angle for push-ups
        if body_angle is not None and body_angle > 0:
            body_text = f"Body: {int(body_angle)}°"
            body_color = Config.GREEN if body_angle > Config.BODY_ALIGNMENT_THRESHOLD else Config.RED
            cv2.putText(frame, body_text, (20, y_pos), Config.FONT, Config.FONT_SCALE,
                       body_color, 2)
            y_pos += 40
        
        # Rep count
        rep_text = f"Reps: {rep_count}"
        cv2.putText(frame, rep_text, (20, y_pos), Config.FONT, Config.FONT_SCALE_LARGE,
                   Config.WHITE, 2)
        y_pos += 40
        
        # Total attempts
        attempt_text = f"Attempts: {total_attempts}"
        cv2.putText(frame, attempt_text, (20, y_pos), Config.FONT, Config.FONT_SCALE,
                   Config.WHITE, 1)
        y_pos += 40
        
        # Stage
        stage_text = f"Stage: {stage}"
        stage_color = Config.GREEN if stage == "UP" else Config.YELLOW
        cv2.putText(frame, stage_text, (20, y_pos), Config.FONT, Config.FONT_SCALE,
                   stage_color, 2)
        y_pos += 40
        
        # Status
        status_text = f"Form: {status}"
        cv2.putText(frame, status_text, (20, y_pos), Config.FONT, Config.FONT_SCALE,
                   color, 2)
        y_pos += 40
        
        # Warnings
        if warnings and len(warnings) > 0:
            warning_text = warnings[0][:30]  # Truncate if too long
            cv2.putText(frame, f"⚠️ {warning_text}", (20, y_pos),
                       Config.FONT, 0.5, Config.RED, 1)
            y_pos += 30
        
        # Min/Max angles
        if max_angle > 0:
            cv2.putText(frame, f"Max: {int(max_angle)}°", (20, y_pos),
                       Config.FONT, 0.6, Config.CYAN, 1)
            y_pos += 30
        if min_angle < 180 and min_angle > 0:
            cv2.putText(frame, f"Min: {int(min_angle)}°", (20, y_pos),
                       Config.FONT, 0.6, Config.CYAN, 1)
            y_pos += 30
        
        # Confidence
        if confidence > 0:
            cv2.putText(frame, f"Confidence: {int(confidence * 100)}%", (20, y_pos),
                       Config.FONT, 0.6, Config.WHITE, 1)
        
        # Right side: Timer and FPS
        elapsed = time.perf_counter() - self.workout_start_time
        timer_text = f"Time: {self._format_time(elapsed)}"
        cv2.putText(frame, timer_text, (w - 200, 40), Config.FONT, 0.7,
                   Config.WHITE, 2)
        
        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (w - 150, 80), Config.FONT, 0.6,
                   Config.WHITE, 1)
        
        # Progress bar
        self._draw_progress_bar(frame, angle, w - 200, 110, 180, 20)
        
        # Bottom controls
        cv2.putText(frame, "R: Reset | Q: Quit", (w - 250, h - 10),
                   Config.FONT, 0.4, Config.WHITE, 1)
        
        cv2.putText(frame, f"AI: {Config.AI_MODEL_NAME}", (10, h - 10),
                   Config.FONT, 0.4, Config.WHITE, 1)
        
        # Good Rep notification
        if self.good_rep_timestamp > 0:
            current_time = time.perf_counter()
            if current_time - self.good_rep_timestamp < Config.GOOD_REP_DISPLAY_TIME:
                cv2.putText(frame, "💪 Good Rep!", (w // 2 - 70, h // 2 - 50),
                           Config.FONT, 1.5, Config.GREEN, 3)
            else:
                self.good_rep_timestamp = 0
    
    def run(self) -> None:
        """Main application loop."""
        print("🏋️ Pose Perfect | AI Gym Trainer")
        print("=" * 50)
        print("Starting webcam... Press 'Q' to quit.")
        print("\nKeyboard Shortcuts:")
        print("  1 - Bicep Curl")
        print("  2 - Push-Up")
        print("  R - Reset Workout")
        print("  Q - Quit")
        print()
        print("💡 For Push-Ups, the system tracks:")
        print("   - Elbow angle for arm movement")
        print("   - Body alignment (Shoulder-Hip-Knee)")
        print("   - Full range of motion validation")
        print(f"🤖 AI Model: {Config.AI_MODEL_NAME}")
        print()
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("ERROR: Failed to capture frame from webcam.")
                break
            
            frame = cv2.flip(frame, 1)
            
            # Detect pose
            landmarks = self.detector.detect_pose(frame)
            
            angle = None
            body_angle = None
            status = "Detecting..."
            stage = "--"
            color = Config.WHITE
            confidence = 0.0
            max_angle = min_angle = 0.0
            arm_used = "none"
            arm_data = None
            body_data = None
            warnings = []
            
            if landmarks:
                # Get full body landmarks for form validation
                body_data = self.detector.get_full_body_landmarks(landmarks, frame.shape[:2])
                
                # Get arm landmarks
                arm_data = self.detector.get_best_arm(landmarks, frame.shape[:2])
                
                if arm_data and body_data:
                    shoulder = arm_data['shoulder']
                    elbow = arm_data['elbow']
                    wrist = arm_data['wrist']
                    confidence = arm_data['confidence']
                    arm_used = arm_data['arm']
                    
                    # Calculate elbow angle
                    angle = calculate_angle(shoulder, elbow, wrist)
                    
                    # Calculate body alignment angle (for push-ups)
                    body_angle = calculate_body_alignment(
                        body_data['shoulder'],
                        body_data['hip'],
                        body_data['knee']
                    )
                    
                    # Update exercise manager with both angles
                    counter = self.exercise_manager.get_current_counter()
                    if hasattr(counter, 'update'):
                        # For push-ups, pass body_angle as well
                        if self.exercise_manager.get_current_exercise_type() == ExerciseType.PUSH_UP:
                            counter.update(angle, body_angle)
                            # Get warnings from counter
                            if hasattr(counter, 'get_form_warnings'):
                                warnings = counter.get_form_warnings()
                        else:
                            counter.update(angle)
                    
                    # Get feedback
                    exercise_type = self.exercise_manager.get_current_exercise_type().value
                    status, color = get_feedback(angle, exercise_type, body_angle, warnings)
                    stage = self.exercise_manager.get_stage()
                    
                    # Check for good rep
                    if self.exercise_manager.last_rep_good:
                        self.good_rep_timestamp = time.perf_counter()
                        self.exercise_manager.last_rep_good = False
                    
                    # Check for alert
                    if self.exercise_manager.should_alert():
                        self.sound_feedback.play_beep()
                        self.exercise_manager.reset_alert()
                    
                    # Get stats
                    counter = self.exercise_manager.get_current_counter()
                    max_angle = counter.max_angle_reached
                    min_angle = counter.min_angle_reached
                    
                    # Draw skeletons
                    self._draw_arm_skeleton(frame, arm_data)
                    self._draw_full_body_skeleton(frame, body_data)
                    
                    # Draw angle arc
                    if elbow:
                        draw_angle_arc(frame, elbow, angle)
                else:
                    cv2.putText(frame, "No arm detected - Adjust position", 
                               (frame.shape[1] // 2 - 150, frame.shape[0] // 2),
                               Config.FONT, 0.8, Config.YELLOW, 2)
            else:
                cv2.putText(frame, "No person detected", (frame.shape[1] // 2 - 100, frame.shape[0] // 2),
                           Config.FONT, 1, Config.RED, 2)
                cv2.putText(frame, "Please stand in front of the camera",
                           (frame.shape[1] // 2 - 150, frame.shape[0] // 2 + 40),
                           Config.FONT, 0.6, Config.RED, 2)
            
            # Draw UI overlay
            self._draw_ui_overlay(frame, angle, 
                                self.exercise_manager.get_count(),
                                self.exercise_manager.get_total_attempts(),
                                status, stage, color, confidence,
                                max_angle, min_angle,
                                body_angle, arm_used, warnings)
            
            self._calculate_fps()
            cv2.imshow(Config.WINDOW_NAME, frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                break
            elif key == ord('1'):
                self.exercise_manager.switch_exercise(ExerciseType.BICEP_CURL)
                print(f"Switched to: {self.exercise_manager.get_current_exercise_name()}")
            elif key == ord('2'):
                self.exercise_manager.switch_exercise(ExerciseType.PUSH_UP)
                print(f"Switched to: {self.exercise_manager.get_current_exercise_name()}")
            elif key == ord('r') or key == ord('R'):
                self.exercise_manager.reset()
                self.workout_start_time = time.perf_counter()
                print("Workout reset!")
        
        self.cleanup()
    
    def cleanup(self) -> None:
        """Release resources and close windows."""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        
        # Print workout summary
        stats = self.exercise_manager.get_statistics()
        exercise_name = self.exercise_manager.get_current_exercise_name()
        
        print("\n" + "=" * 50)
        print("📊 WORKOUT SUMMARY")
        print("=" * 50)
        print(f"Exercise: {exercise_name}")
        print(f"AI Model: {Config.AI_MODEL_NAME}")
        print("-" * 50)
        print(f"Total Reps:     {self.exercise_manager.get_count()}")
        print(f"Total Attempts: {self.exercise_manager.get_total_attempts()}")
        
        if stats:
            if 'accuracy' in stats:
                print(f"Accuracy:       {stats['accuracy']:.1f}%")
            if 'good_reps' in stats:
                print(f"Good Reps:      {int(stats['good_reps'])}")
                print(f"Bad Reps:       {int(stats['bad_reps'])}")
            if 'avg_max_angle' in stats:
                print(f"Avg Extension:  {stats['avg_max_angle']:.1f}°")
            if 'avg_min_angle' in stats:
                print(f"Avg Curl:       {stats['avg_min_angle']:.1f}°")
            if 'avg_body_angle' in stats:
                print(f"Avg Body Angle: {stats['avg_body_angle']:.1f}°")
        
        elapsed = time.perf_counter() - self.workout_start_time
        print("-" * 50)
        print(f"Duration:       {self._format_time(elapsed)}")
        print("=" * 50)
        print("💪 Great workout! Keep it up!")


def main() -> None:
    """Entry point for the application."""
    try:
        app = PosePerfectApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()