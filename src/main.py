import cv2
import time
import argparse
import os
from detector import FaceDetector
from tracker import PointTracker
from utils import DrawingUtils, calculate_fps

def main():
    # 1. Parse Arguments
    parser = argparse.ArgumentParser(description="ForeheadTracker Pro - Tactical Face Tracking")
    parser.add_argument("--input", type=str, help="Path to input video or image file (default: webcam)")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0)")
    args = parser.parse_args()

    # 2. Initialize Source
    is_image = False
    if args.input:
        if not os.path.exists(args.input):
            print(f"Error: Input file {args.input} not found.")
            return
        
        # Check if it's an image
        ext = os.path.splitext(args.input)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.bmp']:
            is_image = True
            cap = None
            frame_static = cv2.imread(args.input)
        else:
            cap = cv2.VideoCapture(args.input)
    else:
        cap = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
        # Set resolution for webcam
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # 3. Validation & Warm-up
    if not is_image:
        if not cap.isOpened():
            print("Error: Could not access video source.")
            return
        if not args.input: # Warm-up only for live webcam
            print("Initializing camera stream...")
            for _ in range(5): cap.read()

    detector = FaceDetector()
    tracker = PointTracker()
    drawer = DrawingUtils()
    
    prev_time = 0
    print("ForeheadTracker Pro System Online. Press 'q' to exit.")

    # 4. Main Processing Loop
    fail_count = 0
    while True:
        if is_image:
            frame = frame_static.copy()
        else:
            success, frame = cap.read()
            if not success:
                fail_count += 1
                if fail_count > 10:
                    print("Source stream ended. Exiting...")
                    break
                continue
            fail_count = 0 

        # Flip horizontally only for live webcam
        if not args.input:
            frame = cv2.flip(frame, 1)

        # 5. Process Frame
        all_landmarks = detector.find_face_landmarks(frame)
        
        if all_landmarks:
            targets = tracker.get_targets_data(all_landmarks, frame)
            for target in targets:
                drawer.draw_corner_brackets(frame, target['bbox'])
                drawer.draw_tactical_reticle(frame, target['center'])
            
            fps, prev_time = calculate_fps(prev_time)
            drawer.draw_minimal_hud(frame, fps, is_tracking=True)
        else:
            fps, prev_time = calculate_fps(prev_time)
            drawer.draw_minimal_hud(frame, fps, is_tracking=False)

        # 6. Display Result
        cv2.imshow('ForeheadTracker Pro | Live', frame)
        
        # 7. Exit Strategy
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # 8. Clean Up
    if cap: cap.release()
    cv2.destroyAllWindows()
    print("System Shutdown Successfully.")

if __name__ == "__main__":
    main()
