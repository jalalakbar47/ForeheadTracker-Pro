import cv2
import numpy as np

class PointTracker:
    def __init__(self, alpha=0.15):
        """
        Initializes the tracker with EMA smoothing.
        alpha=0.15 provides slow, smooth cinematic motion for the reticle.
        """
        self.alpha = alpha
        self.prev_centers = [] 

    def get_targets_data(self, all_faces_landmarks, frame):
        """
        Processes all detected faces, applies EMA smoothing,
        and returns target data including bounding boxes.
        """
        targets = []
        
        if len(all_faces_landmarks) != len(self.prev_centers):
            self.prev_centers = [None] * len(all_faces_landmarks)

        for i, landmarks in enumerate(all_faces_landmarks):
            # 4-Point Average for True Face Center:
            # 33 (L Eye), 263 (R Eye), 1 (Nose Tip), 152 (Chin)
            l_eye = landmarks[33]
            r_eye = landmarks[263]
            nose = landmarks[1]
            chin = landmarks[152]
            
            raw_x = (l_eye[0] + r_eye[0] + nose[0] + chin[0]) // 4
            raw_y = (l_eye[1] + r_eye[1] + nose[1] + chin[1]) // 4
            
            # 2. Apply EMA smoothing (alpha=0.15)
            if self.prev_centers[i] is None:
                smooth_x, smooth_y = raw_x, raw_y
            else:
                smooth_x = int(self.alpha * raw_x + (1 - self.alpha) * self.prev_centers[i][0])
                smooth_y = int(self.alpha * raw_y + (1 - self.alpha) * self.prev_centers[i][1])
            
            center = (smooth_x, smooth_y)
            self.prev_centers[i] = center

            # 3. Calculate Bounding Box with tighter padding
            pts = np.array(landmarks)
            min_x, min_y = np.min(pts, axis=0)
            max_x, max_y = np.max(pts, axis=0)
            
            # Reduce padding (approx 10% instead of 20%)
            pad_w = int((max_x - min_x) * 0.1)
            pad_h = int((max_y - min_y) * 0.1)
            bbox = (min_x - pad_w, min_y - pad_h, max_x + pad_w, max_y + pad_h)

            targets.append({
                "id": i + 1,
                "center": center,
                "bbox": bbox,
                "landmarks": landmarks
            })

        if not all_faces_landmarks:
            self.prev_centers = []

        return targets

        return targets
