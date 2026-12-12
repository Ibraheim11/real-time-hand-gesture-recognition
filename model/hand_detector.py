"""Small CPU detector factory for M1 infrastructure probes, not final inference."""

from pathlib import Path

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def create_smoke_detector(asset: Path) -> vision.HandLandmarker:
    """Initialize a caller-owned detector from a separately retrieved local asset."""
    if not asset.is_file():
        raise FileNotFoundError(f"Retrieve the licensed detector asset first: {asset}")
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=str(asset.resolve()), delegate=python.BaseOptions.Delegate.CPU
        ),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
    )
    return vision.HandLandmarker.create_from_options(options)
