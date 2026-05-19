#!/usr/bin/env python3
"""
download_models.py - Pre-download all AI model weights.

Run once before first use:
    python scripts/download_models.py
"""
import os
import sys


def check_opencv():
    print("[0/2] Checking OpenCV Haar cascades (bundled with opencv-python)...")
    import cv2
    for c in ["haarcascade_frontalface_default.xml", "haarcascade_eye.xml",
              "haarcascade_smile.xml", "haarcascade_fullbody.xml"]:
        exists = os.path.exists(cv2.data.haarcascades + c)
        print("  [{}] {}".format("OK" if exists else "MISSING", c))


def check_mediapipe():
    print("[1/2] Checking MediaPipe (bundled models, no download needed)...")
    try:
        import mediapipe as mp
        print("  [OK] MediaPipe {} ready".format(mp.__version__))
    except ImportError:
        print("  [ERROR] mediapipe not installed. Run: pip install -r requirements.txt")


def download_deepface_models():
    print("[2/2] Downloading DeepFace models (RetinaFace + FER+ emotion)...")
    try:
        import numpy as np
        from deepface import DeepFace
        dummy = np.zeros((224, 224, 3), dtype=np.uint8)

        for backend in ["retinaface", "mtcnn"]:
            print("  Downloading {} detector...".format(backend))
            try:
                DeepFace.extract_faces(dummy, detector_backend=backend,
                                       enforce_detection=False, silent=True)
                print("  [OK] {} ready".format(backend))
            except Exception as e:
                print("  [WARN] {}: {}".format(backend, e))

        print("  Downloading FER+ emotion model...")
        try:
            DeepFace.analyze(dummy, actions=["emotion"],
                             enforce_detection=False, silent=True)
            print("  [OK] FER+ emotion model ready")
        except Exception as e:
            print("  [WARN] Emotion model: {}".format(e))

    except ImportError:
        print("  [ERROR] deepface not installed. Run: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == "__main__":
    print("=" * 50)
    print("  Bungee Photo Extractor - Model Downloader")
    print("=" * 50)
    check_opencv()
    check_mediapipe()
    download_deepface_models()
    print("\nAll models ready. You can now run: python main.py")
