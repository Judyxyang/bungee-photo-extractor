"""
config.py — All tuneable parameters for the Bungee Photo Extractor.
Edit here, or override via CLI flags in main.py.
"""
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class VideoConfig:
    frame_skip: int = 15
    max_resolution: int = 720
    preferred_format: str = "mp4"


@dataclass
class DetectorConfig:
    face_backend: Literal["retinaface","mtcnn","opencv","deepface"] = "retinaface"
    min_face_confidence: float = 0.70
    eye_aspect_ratio_threshold: float = 0.20
    exciting_emotions: list = field(default_factory=lambda: ["happy","surprise","fear"])
    emotion_weights: dict = field(default_factory=lambda: {
        "happy": 0.40, "surprise": 0.40, "fear": 0.20})
    pose_model_complexity: int = 1
    min_pose_confidence: float = 0.40
    arm_spread_threshold: float = 0.45


@dataclass
class ScoringConfig:
    portrait_weights: dict = field(default_factory=lambda: {
        "sharpness": 30, "face_size": 20, "eyes_open": 25, "excitement": 25})
    action_weights: dict = field(default_factory=lambda: {
        "sharpness": 30, "body_size": 20, "arm_spread": 25, "drama": 25})
    min_sharpness: float = 80.0
    min_face_ratio: float = 0.04
    min_body_ratio: float = 0.08
    min_time_gap_seconds: float = 0.5


@dataclass
class SelectionConfig:
    top_portrait: int = 6
    top_action: int = 4


@dataclass
class AlbumConfig:
    photos_per_page: int = 2
    jpeg_quality: int = 95
    page_size: str = "A4_landscape"
    customer_name: str = "Customer"
    base_name: str = "Bungee Location"
    jump_date: str = ""
    encourage_quotes: list = field(default_factory=lambda: [
        "You didn't just jump — you flew.",
        "Courage is not the absence of fear. It's jumping anyway.",
        "The leap you took today proves you can do anything.",
        "Some stories begin with a single brave step off the edge.",
        "You faced the void and said YES. That changes you forever.",
        "Fear had a plan for you. You had a better one.",
        "Every great adventure starts with letting go.",
        "Today you wrote a chapter that only the brave get to tell.",
        "The bravest thing you ever did was jump.",
        "Gravity pulled you down. Your spirit pulled you higher.",
    ])


@dataclass
class AppConfig:
    video:      VideoConfig     = field(default_factory=VideoConfig)
    detector:   DetectorConfig  = field(default_factory=DetectorConfig)
    scoring:    ScoringConfig   = field(default_factory=ScoringConfig)
    selection:  SelectionConfig = field(default_factory=SelectionConfig)
    album:      AlbumConfig     = field(default_factory=AlbumConfig)
    output_dir: str = "output"


DEFAULT_CONFIG = AppConfig()
