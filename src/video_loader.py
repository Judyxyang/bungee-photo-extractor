"""
video_loader.py — Download YouTube videos or open local files.
"""
import os
import cv2
import yt_dlp
from src.config import VideoConfig


def download_youtube(url: str, out_dir: str, cfg: VideoConfig) -> str:
    """Download a YouTube video and return the local path."""
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "source_video.mp4")
    if os.path.exists(out_path):
        print(f"[VideoLoader] Already downloaded: {out_path}")
        return out_path
    print(f"[VideoLoader] Downloading: {url}")
    ydl_opts = {
        "format": (
            f"bestvideo[ext=mp4][height<={cfg.max_resolution}]"
            f"+bestaudio[ext=m4a]/best[ext=mp4][height<={cfg.max_resolution}]"
        ),
        "outtmpl": out_path,
        "quiet": True,
        "merge_output_format": cfg.preferred_format,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    print(f"[VideoLoader] Saved: {out_path}")
    return out_path


def open_video(path: str) -> tuple:
    """Open a video file. Returns (cap, fps, width, height, total_frames)."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {path}")
    fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    return cap, fps, width, height, total
