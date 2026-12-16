"""Separate Apache-2.0 pretrained demo; never loads the academic classifier."""

import hashlib
import math
import os
import tempfile
import urllib.request
from pathlib import Path
from threading import Lock

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from model.inference import InferenceEngine, state_result

LABELS = (
    "Closed_Fist",
    "Open_Palm",
    "Pointing_Up",
    "Thumb_Down",
    "Thumb_Up",
    "Victory",
    "ILoveYou",
)
URL = "https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task"
SHA256 = "97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482"
SIZE = 8373440


def asset(path=Path("assets/gesture_recognizer.task"), opener=urllib.request.urlopen):
    if not path.is_absolute():
        path = Path(__file__).resolve().parents[1] / path

    def verify(payload):
        if len(payload) != SIZE or hashlib.sha256(payload).hexdigest() != SHA256:
            raise ValueError("Demo model checksum mismatch")

    if path.exists():
        verify(path.read_bytes())
        return path
    # Private cloud snapshots already include the reviewed browser demo bundle.
    # Reuse it for uploads/snapshots, avoiding a second network dependency.
    bundled = Path(__file__).resolve().parents[1] / "src/ui/browser_gesture/gesture_recognizer.task"
    if bundled.exists():
        verify(bundled.read_bytes())
        return bundled
    with opener(URL, timeout=30) as response:
        payload = response.read(SIZE + 1)
    verify(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            name = stream.name
            stream.write(payload)
        os.replace(name, path)
    finally:
        if name and Path(name).exists():
            Path(name).unlink()
    return path


def prediction(detected):
    count = len(detected.hand_landmarks)
    result = state_result("no_hand" if count == 0 else "multiple_hands" if count > 1 else "unknown")
    result["hands"] = count
    if count == 1 and detected.gestures and detected.gestures[0]:
        category = detected.gestures[0][0]
        if not math.isfinite(category.score) or not 0 <= category.score <= 1:
            return result
        result["confidence"] = float(category.score)
        if category.category_name in LABELS and category.score >= 0.5:
            result.update(
                state="recognized",
                label=category.category_name,
                message=category.category_name.replace("_", " "),
            )
    result["model"] = "MediaPipe pretrained Cloud Demo"
    return result


class DemoEngine(InferenceEngine):
    def __init__(self, recognizer=None):
        self._lock = Lock()
        self._closed = False
        self._detector = None
        self.error = None
        self.artifact = None
        try:
            self._detector = recognizer or vision.GestureRecognizer.create_from_options(
                vision.GestureRecognizerOptions(
                    base_options=python.BaseOptions(model_asset_buffer=asset().read_bytes()),
                    running_mode=vision.RunningMode.IMAGE,
                    num_hands=2,
                )
            )
        except (OSError, ValueError, RuntimeError) as error:
            self.error = type(error).__name__

    @property
    def available(self):
        return self._detector is not None and not self._closed

    def _detect(self, image):
        return self._detector.recognize(image)

    def _classify(self, detected, hands):
        return prediction(detected)
