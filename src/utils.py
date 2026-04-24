import cv2
import time
import numpy as np
import math

class DrawingUtils:
    def __init__(self):
        self.frame_count = 0
        self.cyan = (255, 255, 0) # BGR for Cyan (#00FFFF)
        self.white = (255, 255, 255)

    def draw_tactical_reticle(self, image, center, base_radius=28):
        """
        Draws a refined cyan tactical reticle with a pulsing outer ring, center dot, and glow effect.
        """
        x, y = center
        self.frame_count += 1
        
        # 1. Pulsing animation
        pulse = math.sin(self.frame_count * 0.08) * 3
        outer_pulse_radius = int(base_radius + 4 + pulse)

        # 2. Create overlay for glow effect
        overlay = image.copy()
        
        # Draw the secondary 30% opacity glow circle (radius+6)
        cv2.circle(overlay, (x, y), base_radius + 6, self.cyan, 1)
        
        # Main center dot (filled, radius 3)
        cv2.circle(overlay, (x, y), 3, self.cyan, -1)
        
        # Main base circle
        cv2.circle(overlay, (x, y), base_radius, self.cyan, 1)
        
        # 3. Draw 4 Outer Tick Lines (12px long, 10px gap from base circle)
        gap = 10
        tick_len = 12
        t = 1 # thickness
        
        # Top
        cv2.line(overlay, (x, y - base_radius - gap), (x, y - base_radius - gap - tick_len), self.cyan, t)
        # Bottom
        cv2.line(overlay, (x, y + base_radius + gap), (x, y + base_radius + gap + tick_len), self.cyan, t)
        # Left
        cv2.line(overlay, (x - base_radius - gap, y), (x - base_radius - gap - tick_len, y), self.cyan, t)
        # Right
        cv2.line(overlay, (x + base_radius + gap, y), (x + base_radius + gap + tick_len, y), self.cyan, t)
        
        # 4. Pulsing Outer Dashed Ring
        num_dashes = 12
        dash_angle = 10
        rotation_speed = 2
        start_rotation = (self.frame_count * rotation_speed) % 360
        
        for i in range(num_dashes):
            start_angle = start_rotation + (i * (360 // num_dashes))
            cv2.ellipse(overlay, (x, y), (outer_pulse_radius, outer_pulse_radius), 0, 
                        start_angle, start_angle + dash_angle, self.cyan, 1)

        # Apply Blend: 50% for main elements, but we'll draw sharp ones on top
        cv2.addWeighted(overlay, 0.4, image, 0.6, 0, image)
        
        # 5. Draw Sharp High-Opacity Elements on top
        cv2.circle(image, (x, y), 3, self.cyan, -1) # Center Dot
        cv2.circle(image, (x, y), base_radius, self.cyan, 1) # Main Circle
        
        # Ticks (drawn again for sharpness)
        cv2.line(image, (x, y - base_radius - gap), (x, y - base_radius - gap - tick_len), self.cyan, t)
        cv2.line(image, (x, y + base_radius + gap), (x, y + base_radius + gap + tick_len), self.cyan, t)
        cv2.line(image, (x - base_radius - gap, y), (x - base_radius - gap - tick_len, y), self.cyan, t)
        cv2.line(image, (x + base_radius + gap, y), (x + base_radius + gap + tick_len, y), self.cyan, t)

    def draw_corner_brackets(self, image, bbox, color=(255, 255, 255), thickness=2, length_ratio=0.25):
        """
        Draws 4 L-shaped white corner brackets around the bounding box.
        """
        x1, y1, x2, y2 = bbox
        w, h = x2 - x1, y2 - y1
        l = int(max(w, h) * length_ratio)

        # Top-Left
        cv2.line(image, (x1, y1), (x1 + l, y1), color, thickness)
        cv2.line(image, (x1, y1), (x1, y1 + l), color, thickness)
        # Top-Right
        cv2.line(image, (x2, y1), (x2 - l, y1), color, thickness)
        cv2.line(image, (x2, y1), (x2, y1 + l), color, thickness)
        # Bottom-Left
        cv2.line(image, (x1, y2), (x1 + l, y2), color, thickness)
        cv2.line(image, (x1, y2), (x1, y2 - l), color, thickness)
        # Bottom-Right
        cv2.line(image, (x2, y2), (x2 - l, y2), color, thickness)
        cv2.line(image, (x2, y2), (x2, y2 - l), color, thickness)

    def draw_minimal_hud(self, image, fps, is_tracking=False):
        """
        Draws a minimal HUD with a black semi-transparent bar background.
        """
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # 1. Background Bar
        overlay = image.copy()
        cv2.rectangle(overlay, (10, 10), (160, 65), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.4, image, 0.6, 0, image)
        
        # 2. FPS (Fixed spacing)
        cv2.putText(image, f"FPS: {int(fps)}", (20, 32), font, 0.45, self.white, 1)
        
        # 3. Status
        if is_tracking:
            cv2.circle(image, (26, 50), 3, self.cyan, -1)
            cv2.putText(image, "TRACKING", (40, 54), font, 0.45, self.cyan, 1)
        else:
            cv2.circle(image, (26, 50), 3, self.white, 1)
            cv2.putText(image, "SCANNING", (40, 54), font, 0.45, self.white, 1)

def calculate_fps(prev_time):
    curr_time = time.time()
    dt = curr_time - prev_time
    fps = 1 / dt if dt > 0 else 0
    return fps, curr_time
