# Model Cards

## RetinaFace (Face Detection)

| Property | Value |
|----------|-------|
| Task | Face detection |
| Architecture | Feature Pyramid Network + SSH context module |
| Training data | WIDER FACE dataset (32,203 images, 393,703 faces) |
| Input | RGB image, any resolution |
| Output | Bounding boxes + 5-point landmarks + confidence |
| Accuracy | 91.4% mAP on WIDER FACE hard set |
| Speed | ~50ms / frame (CPU) |
| When to use | Best accuracy, handles small/occluded/angled faces |

## MTCNN (Face Detection Fallback)

| Property | Value |
|----------|-------|
| Task | Face detection + alignment |
| Architecture | Multi-task cascaded CNNs (P-Net, R-Net, O-Net) |
| Accuracy | 89% on WIDER FACE |
| Speed | ~30ms / frame (CPU) |
| When to use | Faster than RetinaFace, good for portraits |

## FER+ (Emotion Recognition)

| Property | Value |
|----------|-------|
| Task | 8-class facial expression recognition |
| Architecture | VGG-like CNN |
| Training data | FER+ dataset (35,887 images) |
| Classes | angry, disgust, fear, happy, sad, surprise, neutral, contempt |
| Accuracy | ~84% on FER+ test set |
| Speed | ~20ms / frame (CPU) |

## MediaPipe Face Mesh (Eye Detection)

| Property | Value |
|----------|-------|
| Task | 478-landmark face mesh |
| Architecture | BlazeFace + mesh regression |
| Output | 478 3D landmarks per face |
| Speed | Real-time (< 5ms on modern CPU) |
| Eye landmarks | 6 per eye for precise EAR computation |

## MediaPipe BlazePose (Body Pose)

| Property | Value |
|----------|-------|
| Task | 33-landmark full body pose |
| Architecture | Pose detector + landmark regressor |
| Landmarks | 33: shoulders, elbows, wrists, hips, knees, ankles + face |
| Speed | Real-time on CPU |
| When to use | Arm spread, raised arms, freefall pose detection |
