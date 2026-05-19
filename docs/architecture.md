# System Architecture

## Overview

```
YouTube URL / Local File
        │
        ▼
  VideoLoader (yt-dlp / cv2)
        │
        ▼
  Frame Sampler (every N frames)
        │
        ├─── Sharpness Filter ──── reject blurry frames
        │
        ├─── Face Detector ──────── Face found?
        │         │                     │
        │        YES                    NO
        │         │                     │
        │    EyeDetector          PoseDetector
        │    EmotionDetector
        │         │                     │
        │    PortraitScore         ActionScore
        │         │                     │
        └────── FrameSelector (diversity filter)
                      │
                      ▼
               Save Photos (JPEG 95%)
                      │
                      ▼
               AlbumGenerator (PDF)
```

## Detector Fallback Chain

Each detector has a primary (AI) and fallback (OpenCV) implementation:

```
Face:    RetinaFace → MTCNN → OpenCV Haar cascade
Eyes:    MediaPipe Face Mesh → OpenCV eye cascade
Emotion: DeepFace FER+ → OpenCV smile cascade
Pose:    MediaPipe BlazePose → OpenCV body cascade
```

This ensures the system **always produces results**, even without internet
access or when GPU is not available.

## Scoring

### Portrait Score (0-100)
```
30% Sharpness    (Laplacian variance, normalised to 500)
20% Face Size    (bbox area / frame area, normalised to 30%)
25% Eyes Open    (EAR / 0.35, only if eyes_open=True)
25% Excitement   (happy*0.4 + surprise*0.4 + fear*0.2)
```

### Action Score (0-100)
```
30% Sharpness    (Laplacian variance)
20% Body Size    (body bbox / frame area, normalised to 25%)
25% Arm Spread   (wrist-to-wrist / frame width, normalised to 0.8)
25% Drama        (body_size + arm_spread + raise_bonus + edge_density)
```

### Diversity Filter
After ranking, frames within `min_time_gap_seconds` (default 2s) of an
already-selected frame are skipped. This prevents selecting 10 near-identical
frames from the same jump moment.
