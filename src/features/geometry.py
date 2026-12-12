"""Versioned 2D geometry shared by dataset processing and inference."""

import numpy as np

VERSION = "xy-wrist-maxradius-distances-v1"
TIP_PAIRS = (
    (4, 8),
    (4, 12),
    (4, 16),
    (4, 20),
    (8, 12),
    (8, 16),
    (8, 20),
    (12, 16),
    (12, 20),
    (16, 20),
)
FEATURE_NAMES = tuple(f"landmark_{i}_{axis}" for i in range(21) for axis in ("x", "y")) + tuple(
    f"distance_{a}_{b}" for a, b in TIP_PAIRS
)


def features(landmarks) -> np.ndarray:
    """42 wrist-relative xy values plus 10 distances; preserve mirror/orientation.

    Input: ordered MediaPipe 0..20 full-image normalized xy. Image width/height
    metadata is absent from the annotation schema; apply no aspect correction
    in either path. Distances are in this normalized coordinate metric, not pixels.
    Never infer handedness, rotate the hand, or use z. Compatibility is a separate gate.
    """
    points = np.asarray(landmarks, dtype=np.float64)
    if points.shape != (21, 2):
        raise ValueError("Expected exactly (21, 2) ordered xy landmarks")
    if not np.isfinite(points).all():
        raise ValueError("Landmarks must be finite")
    relative = points - points[0]
    scale = np.linalg.norm(relative, axis=1).max()
    if scale <= 1e-8:
        raise ValueError("Degenerate hand scale")
    normalized = relative / scale
    distances = [np.linalg.norm(normalized[a] - normalized[b]) for a, b in TIP_PAIRS]
    return np.concatenate((normalized.reshape(42), distances)).astype(np.float32)
