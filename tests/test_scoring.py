"""
tests/test_scoring.py — Unit tests for scoring and selection.
"""
import pytest
from src.config import ScoringConfig
from src.scoring.frame_scorer import score_portrait, score_action
from src.scoring.frame_selector import select_top_frames
from src.detectors.face_detector import FaceResult
from src.detectors.eye_detector import EyeResult
from src.detectors.emotion_detector import EmotionResult
from src.detectors.pose_detector import PoseResult


cfg = ScoringConfig()


class TestPortraitScore:
    def test_zero_when_no_face(self):
        face    = FaceResult(found=False)
        eye     = EyeResult(detected=False)
        emotion = EmotionResult(detected=False, excitement=0.0)
        assert score_portrait(500, face, eye, emotion, cfg) == 0.0

    def test_high_score_with_good_inputs(self):
        face    = FaceResult(found=True, face_ratio=0.20, confidence=0.95)
        eye     = EyeResult(detected=True, avg_ear=0.35, eyes_open=True)
        emotion = EmotionResult(detected=True, dominant="happy", excitement=0.9)
        score   = score_portrait(400, face, eye, emotion, cfg)
        assert score > 60

    def test_score_bounded_0_100(self):
        face    = FaceResult(found=True, face_ratio=0.99, confidence=1.0)
        eye     = EyeResult(detected=True, avg_ear=0.99, eyes_open=True)
        emotion = EmotionResult(detected=True, excitement=1.0)
        score   = score_portrait(9999, face, eye, emotion, cfg)
        assert 0 <= score <= 100


class TestActionScore:
    def test_zero_when_no_body(self):
        pose = PoseResult(detected=False)
        assert score_action(500, pose, cfg) == 0.0

    def test_score_increases_with_drama(self):
        pose_low  = PoseResult(detected=True, body_ratio=0.10,
                               arm_spread=0.2, drama_score=20)
        pose_high = PoseResult(detected=True, body_ratio=0.30,
                               arm_spread=0.8, drama_score=90)
        assert score_action(300, pose_high, cfg) > score_action(300, pose_low, cfg)


class TestFrameSelector:
    def _make_candidate(self, frame_idx, score):
        import numpy as np
        return {"frame_idx": frame_idx, "score": score,
                "frame": np.zeros((10,10,3), dtype=np.uint8)}

    def test_selects_top_n(self):
        candidates = [self._make_candidate(i*100, 100-i) for i in range(10)]
        selected   = select_top_frames(candidates, top_n=3, fps=30.0, cfg=cfg)
        assert len(selected) == 3

    def test_diversity_filter_applied(self):
        # All frames at t=0 (same moment) — only 1 should be selected
        candidates = [self._make_candidate(0, 100-i) for i in range(5)]
        selected   = select_top_frames(candidates, top_n=5, fps=30.0, cfg=cfg)
        assert len(selected) == 1

    def test_empty_input(self):
        assert select_top_frames([], top_n=5, fps=30.0, cfg=cfg) == []
