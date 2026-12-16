"""Optional local integration; CI retrieves only the small licensed smoke assets."""

import hashlib
import json

import mediapipe as mp
import numpy as np
import pytest
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmark

from model.hand_detector import create_smoke_detector
from model.inference import decode_image
from scripts.fetch_smoke_assets import MANIFEST, ROOT


@pytest.fixture(scope="module")
def detector():
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not all((ROOT / entry["path"]).is_file() for entry in entries):
        pytest.skip("Retrieve reviewed smoke assets: python -m scripts.fetch_smoke_assets")
    for entry in entries:
        assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]
    with create_smoke_detector(ROOT / "assets/hand_landmarker.task") as instance:
        yield instance


@pytest.mark.integration
def test_detector_hand_and_no_hand(detector):
    image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=decode_image((ROOT / "data/samples/thumb_up.jpg").read_bytes()),
    )
    result = detector.detect(image)
    assert len(result.hand_landmarks) == 1
    points = np.array([[p.x, p.y, p.z] for p in result.hand_landmarks[0]])
    assert points.shape == (21, 3)
    assert np.isfinite(points).all()
    assert ((points[:, :2] >= 0) & (points[:, :2] <= 1)).all()
    assert len(result.hand_world_landmarks[0]) == 21
    assert result.handedness[0][0].category_name in {"Left", "Right"}
    assert HandLandmark.WRIST == 0
    assert HandLandmark.PINKY_TIP == 20
    blank = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.zeros((256, 256, 3), np.uint8))
    assert detector.detect(blank).hand_landmarks == []


def test_missing_asset_fails(tmp_path):
    with pytest.raises(FileNotFoundError, match="Retrieve"):
        create_smoke_detector(tmp_path / "absent.task")
