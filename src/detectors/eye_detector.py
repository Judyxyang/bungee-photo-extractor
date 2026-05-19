import cv2
import numpy as np
from dataclasses import dataclass
from typing import Optional

@dataclass
class EyeResult:
    detected: bool
    left_ear: float = 0.0
    right_ear: float = 0.0
    avg_ear: float = 0.0
    eyes_open: bool = False

class EyeDetector:
    def __init__(self, ear_threshold: float = 0.20):
        self.threshold = ear_threshold
        self._eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml')
        self._eye_gl_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml')

    def detect(self, frame, face_roi=None):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h = gray.shape[0]
        upper = gray[:h//2, :]
        eyes = self._eye_cascade.detectMultiScale(upper, 1.1, 3, minSize=(15,15))
        if len(eyes) < 2:
            eyes = self._eye_gl_cascade.detectMultiScale(upper, 1.1, 3, minSize=(15,15))
        count = len(eyes)
        avg_ear = 0.30 if count >= 2 else (0.20 if count == 1 else 0.10)
        return EyeResult(detected=count > 0, avg_ear=avg_ear, eyes_open=count >= 2)

    def close(self):
        pass
