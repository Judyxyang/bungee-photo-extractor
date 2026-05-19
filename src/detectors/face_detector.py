"""
face_detector.py — Robust multi-backend face detection.

Primary backend : RetinaFace (via DeepFace) — high accuracy,
                  handles small / angled / partially occluded faces.
Fallback        : OpenCV Haar cascade — works fully offline,
                  no model download required.

Both paths return a unified FaceResult dataclass.
"""
import cv2
import numpy as np
from dataclasses import dataclass
from typing import Optional


@dataclass
class FaceResult:
    found: bool
    x: int = 0
    y: int = 0
    w: int = 0
    h: int = 0
    confidence: float = 0.0
    face_ratio: float = 0.0        # bbox area / frame area
    is_profile: bool = False


def detect_face_deepface(frame: np.ndarray,
                         backend: str = "retinaface",
                         min_confidence: float = 0.7,
                         frame_area: int = 0) -> FaceResult:
    """
    Detect face using DeepFace backends.
    Backends: retinaface, mtcnn, opencv, deepface (auto).
    """
    try:
        from deepface import DeepFace
        results = DeepFace.extract_faces(
            frame,
            detector_backend=backend,
            enforce_detection=False,
            align=False,
        )
        if not results:
            return FaceResult(found=False)

        # Pick the most confident / largest face
        best = max(results, key=lambda r: r.get("confidence", 0) * (
            r["facial_area"]["w"] * r["facial_area"]["h"]))

        conf = best.get("confidence", 0.0)
        if conf < min_confidence and conf > 0:
            return FaceResult(found=False)

        fa = best["facial_area"]
        x, y, w, h = fa["x"], fa["y"], fa["w"], fa["h"]
        area = frame_area or (frame.shape[0] * frame.shape[1])
        return FaceResult(
            found=True, x=x, y=y, w=w, h=h,
            confidence=conf,
            face_ratio=(w * h) / area,
        )
    except Exception:
        return FaceResult(found=False)


def detect_face_opencv(frame: np.ndarray, frame_area: int = 0) -> FaceResult:
    """Fallback: OpenCV Haar cascade (offline, no downloads)."""
    gray = cv2.equalizeHist(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    area = frame_area or (frame.shape[0] * frame.shape[1])

    frontal = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    profile = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_profileface.xml")

    faces = frontal.detectMultiScale(gray, 1.1, 4, minSize=(40, 40))
    is_profile = False
    if len(faces) == 0:
        faces = profile.detectMultiScale(gray, 1.1, 3, minSize=(40, 40))
        is_profile = True
    if len(faces) == 0:
        return FaceResult(found=False)

    x, y, w, h = max(faces, key=lambda r: r[2] * r[3])
    return FaceResult(
        found=True, x=x, y=y, w=w, h=h, confidence=0.8,
        face_ratio=(w * h) / area, is_profile=is_profile)


def detect_face(frame: np.ndarray,
                backend: str = "retinaface",
                min_confidence: float = 0.7) -> FaceResult:
    """
    Main entry point. Tries DeepFace first, falls back to OpenCV.
    """
    frame_area = frame.shape[0] * frame.shape[1]

    result = detect_face_deepface(frame, backend, min_confidence, frame_area)
    if result.found:
        return result

    # Graceful fallback
    return detect_face_opencv(frame, frame_area)
