#!/usr/bin/env python3
"""
benchmark.py - Measure frame processing throughput.

Usage:
    python scripts/benchmark.py --frames 100
"""
import time
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from src.detectors.sharpness_detector import sharpness_score
from src.detectors.face_detector import detect_face_opencv
from src.detectors.pose_detector import PoseDetector


def benchmark(n_frames: int = 100):
    print("Benchmarking on {} synthetic frames (640x480)...".format(n_frames))
    frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

    t = time.perf_counter()
    for _ in range(n_frames):
        sharpness_score(frame)
    dt = time.perf_counter() - t
    print("  Sharpness    : {:.2f}s total | {:.1f}ms/frame | {:.0f} fps".format(
        dt, 1000 * dt / n_frames, n_frames / dt))

    n = min(n_frames, 20)
    t = time.perf_counter()
    for _ in range(n):
        detect_face_opencv(frame)
    dt = time.perf_counter() - t
    print("  Face (opencv): {:.2f}s total | {:.1f}ms/frame | {:.0f} fps".format(
        dt, 1000 * dt / n, n / dt))

    pose = PoseDetector()
    t = time.perf_counter()
    for _ in range(n):
        pose.detect(frame)
    dt = time.perf_counter() - t
    pose.close()
    print("  Pose         : {:.2f}s total | {:.1f}ms/frame | {:.0f} fps".format(
        dt, 1000 * dt / n, n / dt))

    print("Done.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--frames", type=int, default=100)
    args = p.parse_args()
    benchmark(args.frames)
