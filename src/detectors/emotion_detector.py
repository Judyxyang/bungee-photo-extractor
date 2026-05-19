"""
emotion_detector.py — Emotion recognition via DeepFace (FER+ model).

For bungee jumps we score:
  happy    (big smile, laughing)
  surprise (mouth open, wide eyes — classic jump face)
  fear     (also common just before/during jump)

Fallback: OpenCV smile cascade (detects smiling only).

FER+ model is ~12MB, downloaded automatically on first run.
"""
import cv2
import numpy as np
from dataclasses import dataclass


@dataclass
class EmotionResult:
    detected: bool
    dominant: str = "unknown"
    scores: dict = None          # all emotion probabilities
    excitement: float = 0.0      # composite 0-1 score for bungee context


def analyse_emotion(frame: np.ndarray,
                    emotion_weights: dict = None) -> EmotionResult:
    """
    Analyse emotions in frame using DeepFace FER+ model.
    emotion_weights: e.g. {"happy": 0.4, "surprise": 0.4, "fear": 0.2}
    """
    if emotion_weights is None:
        emotion_weights = {"happy": 0.40, "surprise": 0.40, "fear": 0.20}
    try:
        from deepface import DeepFace
        results = DeepFace.analyze(
            frame,
            actions=["emotion"],
            enforce_detection=False,
            silent=True,
        )
        emo = results[0]["emotion"]
        excitement = sum(
            emo.get(e, 0) * w for e, w in emotion_weights.items()
        ) / 100.0
        return EmotionResult(
            detected=True,
            dominant=max(emo, key=emo.get),
            scores=emo,
            excitement=round(excitement, 3),
        )
    except Exception:
        return _fallback_smile(frame)


def _fallback_smile(frame: np.ndarray) -> EmotionResult:
    """OpenCV smile cascade fallback."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smile = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_smile.xml")
    smiles = smile.detectMultiScale(gray, 1.2, 18, minSize=(25, 15))
    found = len(smiles) > 0
    return EmotionResult(
        detected=found,
        dominant="happy" if found else "neutral",
        scores={"happy": 70 if found else 10},
        excitement=0.5 if found else 0.1,
    )
