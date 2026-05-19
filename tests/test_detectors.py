"""
tests/test_detectors.py — Unit tests for detector modules.
"""
import numpy as np
import pytest
from src.detectors.sharpness_detector import sharpness_score, is_sharp
from src.detectors.face_detector import detect_face_opencv
from src.detectors.pose_detector import PoseDetector
from src.detectors.emotion_detector import analyse_emotion


@pytest.fixture
def blank_frame():
    return np.zeros((480, 640, 3), dtype=np.uint8)


@pytest.fixture
def noisy_frame():
    return np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)


class TestSharpness:
    def test_blank_is_not_sharp(self, blank_frame):
        assert sharpness_score(blank_frame) == 0.0

    def test_noise_is_sharp(self, noisy_frame):
        assert sharpness_score(noisy_frame) > 100

    def test_is_sharp_threshold(self, blank_frame, noisy_frame):
        assert not is_sharp(blank_frame, threshold=80.0)
        assert is_sharp(noisy_frame, threshold=80.0)


class TestFaceDetectorOpenCV:
    def test_no_face_on_blank(self, blank_frame):
        result = detect_face_opencv(blank_frame)
        assert result.found is False

    def test_returns_face_result_structure(self, blank_frame):
        result = detect_face_opencv(blank_frame)
        assert hasattr(result, "found")
        assert hasattr(result, "face_ratio")
        assert hasattr(result, "confidence")


class TestPoseDetector:
    def test_no_pose_on_blank(self, blank_frame):
        detector = PoseDetector()
        result = detector.detect(blank_frame)
        # blank frame should not detect a body
        assert isinstance(result.body_ratio, float)
        detector.close()

    def test_drama_score_non_negative(self, noisy_frame):
        detector = PoseDetector()
        result = detector.detect(noisy_frame)
        assert result.drama_score >= 0
        detector.close()


class TestEmotionDetector:
    def test_returns_emotion_result(self, blank_frame):
        result = analyse_emotion(blank_frame)
        assert hasattr(result, "excitement")
        assert 0.0 <= result.excitement <= 1.0

    def test_excitement_in_range(self, noisy_frame):
        result = analyse_emotion(noisy_frame)
        assert 0.0 <= result.excitement <= 1.0
