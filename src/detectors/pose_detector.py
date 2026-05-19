"""
pose_detector.py — Body pose & action drama scoring via MediaPipe BlazePose.

Scores action shots based on:
  - Body size in frame (larger = better composition)
  - Arm spread (wrist-to-wrist distance relative to frame width)
  - Arms-raised bonus (wrists above shoulders = classic freefall pose)
  - Edge density (rich scene detail)

Fallback: OpenCV upper/full body Haar cascades.
"""
import cv2
import numpy as np
from dataclasses import dataclass
from typing import Optional


@dataclass
class PoseResult:
    detected: bool
    body_ratio: float = 0.0       # body bbox area / frame area
    arm_spread: float = 0.0       # wrist-to-wrist / frame width
    arms_raised: bool = False     # wrists above shoulders
    drama_score: float = 0.0      # composite 0-100
    landmarks: Optional[object] = None


class PoseDetector:
    """Reusable BlazePose detector."""

    # MediaPipe BlazePose landmark indices
    L_WRIST, R_WRIST     = 15, 16
    L_SHOULDER, R_SHOULDER = 11, 12

    def __init__(self, model_complexity: int = 1,
                 min_confidence: float = 0.40):
        self._pose = None
        self.complexity  = model_complexity
        self.min_conf    = min_confidence
        self._use_solutions = False

    def _get_pose(self):
        if self._pose is None:
            try:
                import mediapipe.python.solutions.pose as mp_pose
                self._pose = mp_pose.Pose(
                    static_image_mode=False,
                    model_complexity=self.complexity,
                    min_detection_confidence=self.min_conf,
                    min_tracking_confidence=self.min_conf,
                )
                self._use_solutions = True
            except Exception:
                self._use_solutions = False
        return self._use_solutions

    def detect(self, frame: np.ndarray) -> PoseResult:
        use_sol = self._get_pose()
        if not use_sol:
            return self._fallback_opencv(frame)

        h, w = frame.shape[:2]
        frame_area = h * w
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        out = self._pose.process(rgb)

        if not out.pose_landmarks:
            return self._fallback_opencv(frame)

        lm = out.pose_landmarks.landmark

        def pt(i):
            return np.array([lm[i].x * w, lm[i].y * h])

        def vis(i):
            return lm[i].visibility

        visible = [i for i in range(33) if vis(i) > 0.5]
        if len(visible) < 6:
            return self._fallback_opencv(frame)

        xs = [lm[i].x * w for i in visible]
        ys = [lm[i].y * h for i in visible]
        body_ratio = ((max(xs) - min(xs)) * (max(ys) - min(ys))) / frame_area

        arm_spread = 0.0
        if vis(self.L_WRIST) > 0.4 and vis(self.R_WRIST) > 0.4:
            arm_spread = np.linalg.norm(pt(self.L_WRIST) - pt(self.R_WRIST)) / w

        arms_raised = False
        if (vis(self.L_WRIST) > 0.4 and vis(self.R_WRIST) > 0.4
                and vis(self.L_SHOULDER) > 0.4):
            avg_wrist_y    = (pt(self.L_WRIST)[1] + pt(self.R_WRIST)[1]) / 2
            avg_shoulder_y = (pt(self.L_SHOULDER)[1] + pt(self.R_SHOULDER)[1]) / 2
            arms_raised = avg_wrist_y < avg_shoulder_y  # y flipped in image coords

        # Edge density of whole frame
        edges        = cv2.Canny(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), 50, 150)
        edge_density = np.count_nonzero(edges) / frame_area

        drama = round(
            min(body_ratio / 0.25, 1.0) * 35 +
            min(arm_spread / 0.8,  1.0) * 35 +
            (20.0 if arms_raised else 0.0) +
            min(edge_density * 500, 1.0) * 10,
        2)

        return PoseResult(
            detected=True,
            body_ratio=body_ratio,
            arm_spread=round(arm_spread, 3),
            arms_raised=arms_raised,
            drama_score=drama,
            landmarks=out.pose_landmarks,
        )

    def _fallback_opencv(self, frame: np.ndarray) -> PoseResult:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = frame.shape[:2]
        frame_area = h * w

        body_cascade  = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_fullbody.xml")
        upper_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_upperbody.xml")

        bodies = body_cascade.detectMultiScale(gray, 1.05, 2, minSize=(60, 120))
        uppers = upper_cascade.detectMultiScale(gray, 1.05, 2, minSize=(60, 60))

        best = None
        if len(bodies) > 0:
            best = max(bodies, key=lambda r: r[2] * r[3])
        elif len(uppers) > 0:
            best = max(uppers, key=lambda r: r[2] * r[3])

        if best is None:
            return PoseResult(detected=False)

        bx, by, bw, bh = best
        body_ratio = (bw * bh) / frame_area
        arm_spread = bw / w

        edges        = cv2.Canny(gray, 50, 150)
        edge_density = np.count_nonzero(edges) / frame_area

        drama = round(
            min(body_ratio / 0.2, 1.0) * 40 +
            min(arm_spread / 0.5, 1.0) * 30 +
            min(edge_density * 500, 1.0) * 10,
        2)
        return PoseResult(
            detected=True, body_ratio=body_ratio,
            arm_spread=round(arm_spread, 3), drama_score=drama)

    def close(self):
        if self._pose is not None and self._use_solutions:
            self._pose.close()
