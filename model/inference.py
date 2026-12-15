"""Frozen trusted inference, bounded image decode and session-owned CPU detection."""

import io
import json
import time
import warnings
from pathlib import Path
from threading import Lock

import cv2
import mediapipe as mp
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from model.hand_detector import create_smoke_detector
from model.runtime import GestureArtifact
from src.cloud import detector_asset
from src.data.acquisition import sha256

MODEL_SHA = "4304fa74b6f7609b010c12b974a0df39c9aa87de80bdf58a527404534ae13a83"
MANIFEST_SHA = "7565669792e88542fdfecb540f7f48fdcba0513db118876ba2de2c856075a413"
EXPORT = Path("model/artifacts/m4-m5/export")
FREEZE = Path("reports/metrics/m5-freeze.json")
MAX_BYTES = 10 * 1024**2
MAX_PIXELS = 12_000_000
MAX_SIDE = 4096
EDGES = (
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (0, 17),
    (17, 18),
    (18, 19),
    (19, 20),
)
MESSAGES = {
    "stopped": "Camera stopped. Start again for a new session.",
    "waiting": "Waiting for a camera frame…",
    "detector_error": "Hand detection failed. Check the detector asset and restart.",
    "classifier_error": "Classification failed. Retry with a verified model.",
    "render_error": "Preview unavailable. Restart the camera or retry the image.",
    "recognized": "Recognized gesture",
    "unknown": "Unknown or low-confidence gesture.",
    "no_hand": "No hand detected",
    "multiple_hands": "Show one hand at a time",
    "invalid_landmarks": "Hand landmarks are invalid; reposition your hand",
    "invalid_input": "Choose a valid JPEG, PNG or WebP image within the limits",
    "model_unavailable": "Trusted model unavailable; see the local application guide",
}


def accepted_artifact():
    """Pin both model and policy to accepted M5 hashes before trusted deserialization."""
    frozen = json.loads(FREEZE.read_text())
    if (
        not frozen.get("selection_frozen")
        or frozen["model_sha256"] != MODEL_SHA
        or frozen["manifest_sha256"] != MANIFEST_SHA
        or sha256(EXPORT / "classifier.joblib") != MODEL_SHA
        or sha256(EXPORT / "manifest.json") != MANIFEST_SHA
    ):
        raise ValueError("Accepted model/policy checksum mismatch")
    artifact = GestureArtifact.load(EXPORT)
    if (
        artifact.manifest["threshold"] != frozen["threshold"]
        or abs(frozen["threshold"] - 0.97) > 1e-12
    ):
        raise ValueError("Frozen threshold mismatch")
    return artifact


def validate_rgb(rgb):
    if (
        not isinstance(rgb, np.ndarray)
        or rgb.dtype != np.uint8
        or rgb.ndim != 3
        or rgb.shape[2] != 3
        or min(rgb.shape[:2]) < 2
        or rgb.shape[0] * rgb.shape[1] > MAX_PIXELS
        or max(rgb.shape[:2]) > MAX_SIDE
    ):
        raise ValueError("Expected bounded uint8 RGB image")
    return np.ascontiguousarray(rgb)


def decode_image(payload):
    if not isinstance(payload, bytes) or not 0 < len(payload) <= MAX_BYTES:
        raise ValueError("Image must be between 1 byte and 10 MiB")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(payload)) as image:
                if (
                    image.format not in ("JPEG", "PNG", "WEBP")
                    or getattr(image, "n_frames", 1) != 1
                ):
                    raise ValueError("Only still JPEG, PNG or WebP images are supported")
                w, h = image.size
                if w * h > MAX_PIXELS or max(w, h) > MAX_SIDE or min(w, h) < 2:
                    raise ValueError("Image exceeds 12 megapixels or 4096 pixels per side")
                image.load()
                # Honor display orientation, never mirror; detector sees exactly this image.
                return validate_rgb(np.array(ImageOps.exif_transpose(image).convert("RGB")))
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as error:
        raise ValueError("Image could not be decoded safely") from error


def bgr_to_rgb(bgr):
    return cv2.cvtColor(validate_rgb(bgr), cv2.COLOR_BGR2RGB)


def overlay(rgb, result, hands):
    canvas = rgb.copy()
    h, w = canvas.shape[:2]
    for hand in hands:
        points = np.asarray(hand)
        if points.shape != (21, 2) or not np.isfinite(points).all():
            continue
        pixels = np.rint(np.clip(points, 0, 1) * [w - 1, h - 1]).astype(int)
        for a, b in EDGES:
            cv2.line(canvas, tuple(pixels[a]), tuple(pixels[b]), (40, 211, 230), 2, cv2.LINE_AA)
        for p in pixels:
            cv2.circle(canvas, tuple(p), 3, (255, 255, 255), -1, cv2.LINE_AA)
    text = result["label"] if result["state"] == "recognized" else result["state"].replace("_", " ")
    if result["confidence"] is not None:
        text += f" | {result['confidence']:.1%}"
    cv2.rectangle(canvas, (0, 0), (min(w - 1, 650), min(h - 1, 40)), (9, 19, 37), -1)
    cv2.putText(
        canvas, text, (9, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (102, 230, 255), 2, cv2.LINE_AA
    )
    return canvas


def state_result(state):
    return {
        "state": state,
        "label": None,
        "confidence": None,
        "message": MESSAGES[state],
        "hands": 0,
        "detector_ms": 0.0,
        "classifier_ms": 0.0,
        "processing_ms": 0.0,
    }


class InferenceEngine:
    def __init__(self, artifact=None, detector_factory=None):
        self._lock = Lock()
        self._closed = False
        self._detector = None
        self.error = None
        try:
            self.artifact = artifact if artifact is not None else accepted_artifact()
            factory = detector_factory or (lambda: create_smoke_detector(detector_asset()))
            self._detector = factory()
        except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
            self.error = type(error).__name__
            self.artifact = None

    @property
    def available(self):
        return self.artifact is not None and self._detector is not None and not self._closed

    def _detect(self, image):
        return self._detector.detect(image)

    def _classify(self, detected, hands):
        return self.artifact.predict_hands(hands)

    def process(self, rgb):
        start = time.perf_counter()
        try:
            rgb = validate_rgb(rgb)
        except ValueError:
            return state_result("invalid_input"), None
        with self._lock:
            if not self.available:
                return state_result("model_unavailable"), rgb
            # Only boundary exceptions are translated. Never retry a failed overlay.
            stage = "detector_error"
            try:
                detected = self._detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
                detected_at = time.perf_counter()
                stage = "invalid_landmarks"
                hands = [[[p.x, p.y] for p in hand] for hand in detected.hand_landmarks]
                if any(len(hand) != 21 or not np.isfinite(hand).all() for hand in hands):
                    raise ValueError("Malformed landmark set")
                stage = "classifier_error"
                prediction = self._classify(detected, hands)
                result = {
                    **prediction,
                    "message": prediction.get("message") or MESSAGES[prediction["state"]],
                    "hands": len(hands),
                    "detector_ms": (detected_at - start) * 1000,
                    "classifier_ms": (time.perf_counter() - detected_at) * 1000,
                }
                stage = "render_error"
                annotated = overlay(rgb, result, hands)
            except (
                ValueError,
                RuntimeError,
                TypeError,
                LookupError,
                AttributeError,
                OSError,
                OverflowError,
                cv2.error,
            ):
                result, annotated = state_result(stage), rgb
            result["processing_ms"] = (time.perf_counter() - start) * 1000
            return result, annotated

    def close(self):
        with self._lock:
            detector, self._detector = self._detector, None
            self._closed = True
            if detector is not None:
                detector.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
