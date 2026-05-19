# Model Weights

AI model weights are **not stored in this repository** (too large for git).

## Download All Models

```bash
python scripts/download_models.py
```

## Models Used

| Model | Size | Purpose | Source |
|-------|------|---------|--------|
| RetinaFace | ~98MB | Face detection | Auto via DeepFace |
| MTCNN | ~3MB | Face detection (fallback) | Auto via DeepFace |
| FER+ CNN | ~12MB | Emotion recognition | Auto via DeepFace |
| BlazePose | bundled | Body pose (33 landmarks) | Bundled in mediapipe |
| Face Mesh | bundled | Eye landmarks (478 pts) | Bundled in mediapipe |
| Haar cascades | bundled | Offline fallback | Bundled in opencv-python |

## Storage

After running `download_models.py`, DeepFace saves weights to:
- Linux/Mac: `~/.deepface/weights/`
- Windows: `C:\Users\YOU\.deepface\weights\`

MediaPipe and OpenCV models are bundled in their packages — no separate download needed.
