"""
pipeline.py - End-to-end orchestration.
"""
import os
import cv2
from src.config import AppConfig
from src.video_loader import open_video
from src.detectors.sharpness_detector import sharpness_score
from src.detectors.face_detector import detect_face
from src.detectors.eye_detector import EyeDetector
from src.detectors.emotion_detector import analyse_emotion
from src.detectors.pose_detector import PoseDetector
from src.scoring.frame_scorer import score_portrait, score_action
from src.scoring.frame_selector import select_top_frames
from src.album.album_generator import generate_album


def run_pipeline(video_path: str, cfg: AppConfig) -> dict:
    cap, fps, w, h, total = open_video(video_path)
    frame_area = w * h

    print("[Pipeline] Video: {}x{} @ {:.0f}fps | {} frames ({:.0f}s)".format(
        w, h, fps, total, total / fps))
    print("[Pipeline] Sampling every {} frames (~{:.1f}s per sample)".format(
        cfg.video.frame_skip, cfg.video.frame_skip / fps))

    eye_detector  = EyeDetector(cfg.detector.eye_aspect_ratio_threshold)
    pose_detector = PoseDetector(cfg.detector.pose_model_complexity,
                                 cfg.detector.min_pose_confidence)

    portrait_candidates = []
    action_candidates   = []
    frame_idx = processed = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_idx % cfg.video.frame_skip == 0:
                processed += 1
                sharp = sharpness_score(frame)

                if sharp >= cfg.scoring.min_sharpness:
                    face = detect_face(frame, cfg.detector.face_backend,
                                       cfg.detector.min_face_confidence)

                    if face.found and face.face_ratio >= cfg.scoring.min_face_ratio:
                        eye     = eye_detector.detect(frame)
                        emotion = analyse_emotion(frame, cfg.detector.emotion_weights)
                        p_score = score_portrait(sharp, face, eye, emotion, cfg.scoring)
                        portrait_candidates.append({
                            "type":       "portrait",
                            "frame_idx":  frame_idx,
                            "timestamp":  round(frame_idx / fps, 2),
                            "score":      p_score,
                            "sharpness":  round(sharp, 1),
                            "face_ratio": round(face.face_ratio * 100, 1),
                            "eyes_open":  eye.eyes_open,
                            "eye_ear":    eye.avg_ear,
                            "emotion":    emotion.dominant,
                            "excitement": emotion.excitement,
                            "frame":      frame.copy(),
                        })
                    else:
                        pose    = pose_detector.detect(frame)
                        a_score = score_action(sharp, pose, cfg.scoring)
                        if a_score > 10:
                            action_candidates.append({
                                "type":        "action",
                                "frame_idx":   frame_idx,
                                "timestamp":   round(frame_idx / fps, 2),
                                "score":       a_score,
                                "sharpness":   round(sharp, 1),
                                "body_ratio":  round(pose.body_ratio * 100, 1),
                                "arm_spread":  pose.arm_spread,
                                "drama_score": pose.drama_score,
                                "frame":       frame.copy(),
                            })

                if processed % 40 == 0:
                    print("  [{} samples] portraits: {} | actions: {}".format(
                        processed, len(portrait_candidates), len(action_candidates)))
            frame_idx += 1
    finally:
        cap.release()
        eye_detector.close()
        pose_detector.close()

    best_portraits = select_top_frames(portrait_candidates,
                                       cfg.selection.top_portrait, fps, cfg.scoring)
    best_actions   = select_top_frames(action_candidates,
                                       cfg.selection.top_action, fps, cfg.scoring)

    print("\n[Pipeline] Selected: {} portrait | {} action shots".format(
        len(best_portraits), len(best_actions)))

    photo_paths = _save_photos(best_portraits + best_actions,
                               cfg.output_dir, cfg.album.jpeg_quality)
    album_path  = generate_album(photo_paths, cfg.output_dir, cfg.album)

    return {
        "photos":         photo_paths,
        "album":          album_path,
        "portrait_count": len(best_portraits),
        "action_count":   len(best_actions),
    }


def _save_photos(frames: list, out_dir: str, quality: int) -> list:
    photos_dir = os.path.join(out_dir, "best_photos")
    os.makedirs(photos_dir, exist_ok=True)
    paths = []
    for item in frames:
        fname = "{}_{:02d}_t{:.1f}s_score{}.jpg".format(
            item["type"], len(paths) + 1, item["timestamp"], item["score"])
        path = os.path.join(photos_dir, fname)
        cv2.imwrite(path, item["frame"], [cv2.IMWRITE_JPEG_QUALITY, quality])
        paths.append(path)
        print("  Saved: " + fname)
    return paths
