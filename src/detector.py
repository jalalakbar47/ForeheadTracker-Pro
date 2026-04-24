import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import os

class FaceDetector:
    def __init__(self, model_path='assets/face_landmarker.task', max_faces=5):
        """
        Initializes the MediaPipe Face Landmarker (Tasks API).
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}. Please ensure it is downloaded.")

        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=max_faces,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            running_mode=vision.RunningMode.IMAGE
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)

    def find_face_landmarks(self, frame):
        """
        Processes a BGR frame and returns a list of lists using the Tasks API.
        Each sub-list contains 468+ (x, y) pixel coordinates for one face.
        """
        h, w, _ = frame.shape
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Convert to MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detection
        detection_result = self.detector.detect(mp_image)
        
        all_faces_landmarks = []
        if not detection_result.face_landmarks:
            return []
            
        for face_landmarks in detection_result.face_landmarks:
            landmark_list = []
            for lm in face_landmarks:
                # Tasks API landmarks have x, y, z as well
                px_x, px_y = int(lm.x * w), int(lm.y * h)
                landmark_list.append((px_x, px_y))
            all_faces_landmarks.append(landmark_list)
            
        return all_faces_landmarks
