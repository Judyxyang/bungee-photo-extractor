# 🪂 Bungee Jump Photo Extractor & Album Generator

> Automatically extract the **best action photos** from a bungee jumping video and generate a beautiful **PDF memory album** — powered by multi-model AI.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📸 What It Does

Given a bungee jumping video (YouTube URL or local file), the system:
1. **Extracts frames** at configurable intervals
2. **Scores every frame** using a multi-model AI pipeline
3. **Selects the best** portrait shots AND dramatic action shots
4. **Generates a PDF album** with cover, photos, and personalised encouraging words

## 🗂️ Project Structure

```
bungee-photo-extractor/
├── src/
│   ├── detectors/
│   │   ├── face_detector.py        # Multi-model face detection
│   │   ├── eye_detector.py         # Eye openness (MediaPipe Face Mesh)
│   │   ├── emotion_detector.py     # Emotion scoring (DeepFace)
│   │   ├── pose_detector.py        # Body pose & action drama (MediaPipe Pose)
│   │   └── sharpness_detector.py   # Blur / sharpness scoring
│   ├── scoring/
│   │   ├── frame_scorer.py         # Composite score engine
│   │   └── frame_selector.py       # Top-N selection with diversity filter
│   ├── album/
│   │   └── album_generator.py      # PDF album builder
│   ├── video_loader.py             # YouTube download + local file
│   ├── config.py                   # All tuneable parameters
│   └── pipeline.py                 # End-to-end orchestration
├── models/
│   └── README.md                   # Model download instructions
├── data/samples/                   # Sample output photos
├── output/                         # Default output directory
├── tests/                          # Unit tests
├── docs/                           # Architecture & model cards
├── scripts/
│   ├── download_models.py          # Pre-download AI weights
│   └── benchmark.py               # Performance benchmark
├── main.py                         # CLI entry point
├── requirements.txt
├── requirements-dev.txt
└── .gitignore
```

## 🚀 Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/bungee-photo-extractor.git
cd bungee-photo-extractor
pip install -r requirements.txt
python scripts/download_models.py
python main.py --url "https://www.youtube.com/watch?v=VYBbm9fhbgw" \
               --name "Sarah Lee" --base "Whistler Bungee" --date "2024-06-15"
```

## 🧠 AI Models Used

| Task | Model | Library |
|------|-------|---------|
| Face detection | RetinaFace | DeepFace |
| Eye openness | Face Mesh (478 landmarks) | MediaPipe |
| Emotion recognition | FER+ CNN | DeepFace |
| Body pose | BlazePose (33 landmarks) | MediaPipe |
| Blur detection | Laplacian variance | OpenCV |
| Fallback face | Haar cascade | OpenCV |

## 📊 Scoring System

**Portrait Score** = Sharpness(30%) + Face Size(20%) + Eyes Open(25%) + Excitement(25%)

**Action Score** = Sharpness(30%) + Body Size(20%) + Arm Spread(25%) + Drama(25%)

A **diversity filter** ensures selected frames are at least 2 seconds apart.

## ⚙️ CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| --url | — | YouTube video URL |
| --video | — | Local video file path |
| --name | Customer | Customer name for album |
| --base | Location | Bungee base name for album |
| --date | today | Jump date |
| --portrait | 6 | Max portrait shots |
| --action | 4 | Max action shots |
| --skip | 15 | Sample every N frames |
| --detector | retinaface | Face detector backend |
| --no-album | — | Skip album generation |

## 📄 License

MIT — see LICENSE
