"""Inspect the actual runtime contract without performing gesture classification."""

import json
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmark

from model.hand_detector import create_smoke_detector
from model.inference import decode_image
from scripts.fetch_smoke_assets import ROOT, fetch


def probe() -> dict:
    fetch()
    image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=decode_image((ROOT / "data/samples/thumb_up.jpg").read_bytes()),
    )
    rgb = image.numpy_view()[:, :, :3]
    with create_smoke_detector(ROOT / "assets/hand_landmarker.task") as detector:
        hand = detector.detect(image)
        blank = detector.detect(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=np.zeros((256, 256, 3), dtype=np.uint8))
        )
        mirrored = detector.detect(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb[:, ::-1]))
        )
        height, width = rgb.shape[:2]
        padded = np.zeros((height, width * 2, 3), dtype=np.uint8)
        padded[:, :width] = rgb
        wide = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=padded))
    if len(hand.hand_landmarks) != 1 or len(hand.hand_landmarks[0]) != 21:
        raise RuntimeError("Hand fixture did not produce one 21-point hand")
    coordinates = np.array([[p.x, p.y, p.z] for p in hand.hand_landmarks[0]])
    if not np.isfinite(coordinates).all() or blank.hand_landmarks:
        raise RuntimeError("Detector contract check failed")
    report = {
        "fixture_shape_hwc": list(rgb.shape),
        "hands": len(hand.hand_landmarks),
        "points_per_hand": 21,
        "dimensions": 3,
        "xy_min": coordinates[:, :2].min(axis=0).tolist(),
        "xy_max": coordinates[:, :2].max(axis=0).tolist(),
        "handedness": [[c.category_name, c.score] for c in hand.handedness[0]],
        "mirrored_handedness": [[c.category_name, c.score] for h in mirrored.handedness for c in h],
        "blank_hands": len(blank.hand_landmarks),
        "wide_canvas_hands": len(wide.hand_landmarks),
        "wrist_xy": coordinates[0, :2].tolist(),
        "wide_canvas_wrist_xy": [[h[0].x, h[0].y] for h in wide.hand_landmarks],
        "index_order": {name: int(value) for name, value in HandLandmark.__members__.items()},
        "opencv_version": cv2.__version__,
        "hagrid_parity": "NOT VERIFIED: same-image HaGRID comparison required in M2",
    }
    return report


if __name__ == "__main__":
    destination = Path("reports/evidence/m1-detector.json")
    try:
        result = probe()
    except Exception as error:
        destination.write_text(
            json.dumps(
                {
                    "status": "BLOCKED",
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "landmark_extraction": "NOT VERIFIED",
                    "hagrid_parity": "NOT VERIFIED",
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        raise
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
