"""
frame_selector.py — Select top-N frames with diversity filter.

Diversity filter: prevents selecting near-identical frames
by enforcing a minimum time gap between selections.
"""
from src.config import ScoringConfig


def select_top_frames(candidates: list, top_n: int,
                      fps: float, cfg: ScoringConfig) -> list:
    """
    From a list of scored frame dicts, select the top-N
    while ensuring at least `min_time_gap_seconds` between any two selected.

    candidates: list of dicts with keys: score, frame_idx, frame, ...
    """
    if not candidates:
        return []

    sorted_frames = sorted(candidates, key=lambda x: x["score"], reverse=True)
    min_gap_frames = cfg.min_time_gap_seconds * fps
    selected = []

    for candidate in sorted_frames:
        if len(selected) >= top_n:
            break
        idx = candidate["frame_idx"]
        too_close = any(
            abs(idx - s["frame_idx"]) < min_gap_frames
            for s in selected
        )
        if not too_close:
            selected.append(candidate)

    return selected
