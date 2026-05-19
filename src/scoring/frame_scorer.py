"""
frame_scorer.py — Composite score engine.

Combines sharpness, face, eye, emotion, and pose signals
into a single 0-100 score for portrait and action shots.
"""
import numpy as np
from dataclasses import dataclass
from src.config import ScoringConfig
from src.detectors.sharpness_detector import sharpness_score
from src.detectors.face_detector import FaceResult
from src.detectors.eye_detector import EyeResult
from src.detectors.emotion_detector import EmotionResult
from src.detectors.pose_detector import PoseResult


@dataclass
class FrameScore:
    frame_type: str     # "portrait" | "action" | "rejected"
    total: float
    sharpness: float
    face_ratio: float
    eye_score: float
    emotion_score: float
    body_score: float
    drama_score: float


def score_portrait(sharp: float, face: FaceResult,
                   eye: EyeResult, emotion: EmotionResult,
                   cfg: ScoringConfig) -> float:
    """Return composite portrait score 0-100."""
    w = cfg.portrait_weights
    sharp_n   = min(sharp / 500.0, 1.0) * w["sharpness"]
    face_n    = min(face.face_ratio / 0.30, 1.0) * w["face_size"] if face.found else 0
    eye_n     = (eye.avg_ear / 0.35) * w["eyes_open"] if eye.eyes_open else 0
    excite_n  = emotion.excitement * w["excitement"]
    return round(max(0.0, sharp_n + face_n + eye_n + excite_n), 2)


def score_action(sharp: float, pose: PoseResult,
                 cfg: ScoringConfig) -> float:
    """Return composite action score 0-100."""
    if not pose.detected or pose.body_ratio < cfg.min_body_ratio:
        return 0.0
    w = cfg.action_weights
    sharp_n  = min(sharp / 500.0, 1.0) * w["sharpness"]
    body_n   = min(pose.body_ratio / 0.25, 1.0) * w["body_size"]
    spread_n = min(pose.arm_spread / 0.8, 1.0) * w["arm_spread"]
    drama_n  = (pose.drama_score / 100.0) * w["drama"]
    return round(max(0.0, sharp_n + body_n + spread_n + drama_n), 2)
