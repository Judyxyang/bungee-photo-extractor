#!/usr/bin/env python3
"""
main.py - CLI entry point for the Bungee Jump Photo Extractor.

Usage:
    python main.py --url "https://youtube.com/..." --name "Sarah" --base "Whistler Bungee"
    python main.py --video my_jump.mp4 --name "Alex" --no-album
"""
import argparse
import sys
import os
from datetime import date
from src.config import (AppConfig, AlbumConfig, DetectorConfig,
                        ScoringConfig, SelectionConfig, VideoConfig)
from src.video_loader import download_youtube
from src.pipeline import run_pipeline


def parse_args():
    p = argparse.ArgumentParser(
        description="Bungee Jump Photo Extractor & Album Generator",
    )
    src = p.add_mutually_exclusive_group(required=False)
    src.add_argument("--url",   help="YouTube video URL")
    src.add_argument("--video", help="Local video file path")
    p.add_argument("--name",     default="Customer",        help="Customer name")
    p.add_argument("--base",     default="Bungee Location", help="Bungee base name")
    p.add_argument("--date",     default=str(date.today()), help="Jump date (YYYY-MM-DD)")
    p.add_argument("--portrait", type=int,   default=6,     help="Max portrait shots")
    p.add_argument("--action",   type=int,   default=4,     help="Max action shots")
    p.add_argument("--skip",     type=int,   default=15,    help="Sample every N frames")
    p.add_argument("--min-sharp", type=float, default=80.0, help="Min sharpness score")
    p.add_argument("--min-face",  type=float, default=0.04, help="Min face/frame ratio")
    p.add_argument("--detector",  default="retinaface",
                   choices=["retinaface", "mtcnn", "opencv", "deepface"],
                   help="Face detector backend")
    p.add_argument("--out",      default="output",   help="Output directory")
    p.add_argument("--no-album", action="store_true", help="Skip album generation")
    return p.parse_args()


def main():
    args = parse_args()
    url = args.url or (None if args.video else
                       "https://www.youtube.com/watch?v=VYBbm9fhbgw")

    cfg = AppConfig(
        video=VideoConfig(frame_skip=args.skip),
        detector=DetectorConfig(face_backend=args.detector),
        scoring=ScoringConfig(
            min_sharpness=args.min_sharp,
            min_face_ratio=args.min_face,
        ),
        selection=SelectionConfig(
            top_portrait=args.portrait,
            top_action=args.action,
        ),
        album=AlbumConfig(
            customer_name=args.name,
            base_name=args.base,
            jump_date=args.date,
        ),
        output_dir=args.out,
    )

    print("=" * 62)
    print("  Bungee Jump Photo Extractor & Album Generator")
    print("=" * 62)
    print("  Customer  : " + args.name)
    print("  Location  : " + args.base)
    print("  Date      : " + args.date)
    print("  Detector  : " + args.detector)
    print("=" * 62)

    if args.video:
        video_path = args.video
        if not os.path.exists(video_path):
            print("ERROR: Video file not found: " + video_path)
            sys.exit(1)
    else:
        video_path = download_youtube(url, args.out, cfg.video)

    result = run_pipeline(video_path, cfg)

    if args.no_album and "album" in result:
        os.remove(result["album"])

    print("\nDone!")
    print("  Photos : " + args.out + "/best_photos/")
    if not args.no_album:
        print("  Album  : " + str(result.get("album", "")))


if __name__ == "__main__":
    main()
