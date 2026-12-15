"""Separate Apache-2.0 pretrained demo; never loads the academic classifier."""

import hashlib
import os
import tempfile
import time
import urllib.request
from pathlib import Path
from threading import Lock

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from model.inference import InferenceEngine, overlay, state_result, validate_rgb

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
    def verify(payload):
        if len(payload) != SIZE or hashlib.sha256(payload).hexdigest() != SHA256:
            raise ValueError("Demo model checksum mismatch")

    if path.exists():
        verify(path.read_bytes())
        return path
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
                    base_options=python.BaseOptions(model_asset_path=str(asset())),
                    running_mode=vision.RunningMode.IMAGE,
                    num_hands=2,
                )
            )
        except (OSError, ValueError, RuntimeError) as error:
            self.error = type(error).__name__

    @property
    def available(self):
        return self._detector is not None and not self._closed

    def process(self, rgb):
        start = time.perf_counter()
        try:
            rgb = validate_rgb(rgb)
        except ValueError:
            return state_result("invalid_input"), None
        with self._lock:
            if not self.available:
                result = state_result("model_unavailable")
                return result, overlay(rgb, result, [])
            try:
                detected = self._detector.recognize(
                    mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                )
                result = prediction(detected)
                hands = [[[p.x, p.y] for p in hand] for hand in detected.hand_landmarks]
                result["detector_ms"] = (time.perf_counter() - start) * 1000
                result["processing_ms"] = result["detector_ms"]
                return result, overlay(rgb, result, hands)
            except (ValueError, RuntimeError, TypeError, IndexError):
                result = state_result("invalid_landmarks")
                return result, overlay(rgb, result, [])
