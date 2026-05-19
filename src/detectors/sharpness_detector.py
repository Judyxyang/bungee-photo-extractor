"""
sharpness_detector.py — Detect frame blur using Laplacian variance.

Higher score = sharper image.
Rule of thumb thresholds:
  < 50   very blurry
  50-100 moderate blur
  100+   acceptably sharp
  300+   very sharp
"""
import cv2
import numpy as np


def sharpness_score(frame: np.ndarray) -> float:
    """Return Laplacian variance of the frame (higher = sharper)."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def is_sharp(frame: np.ndarray, threshold: float = 80.0) -> bool:
    return sharpness_score(frame) >= threshold
