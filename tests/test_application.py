"""Image, inference and session safety; synthetic states distinct from real acceptance."""

import asyncio
import io
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

import av
import numpy as np
import pytest
from PIL import Image

from model.inference import InferenceEngine, bgr_to_rgb, decode_image, overlay
from model.predict import predict_gesture
from src.ui.content import benchmark
from src.ui.session import LiveSession


class Detector:
    def __init__(self, hands):
        self.hands = hands
        self.closed = False

    def detect(self, image):
        return SimpleNamespace(hand_landmarks=self.hands)

    def close(self):
        self.closed = True


class Classifier:
    def __init__(self, state):
        self.state = state
        self.seen = None

    def predict_hands(self, hands):
        self.seen = hands
        state = "no_hand" if not hands else "multiple_hands" if len(hands) > 1 else self.state
        return {
            "state": state,
            "label": "like" if state == "recognized" else None,
            "confidence": 0.98 if state in ("recognized", "unknown") else None,
        }


def hand():
    return [SimpleNamespace(x=0.2 + i * 0.02, y=0.2 + i * 0.02, z=999) for i in range(21)]


def test_decode_and_color_contract():
    rgb = np.zeros((24, 32, 3), np.uint8)
    rgb[:, :, 0] = 255
    stream = io.BytesIO()
    Image.fromarray(rgb).save(stream, format="PNG")
    np.testing.assert_array_equal(decode_image(stream.getvalue()), rgb)
    np.testing.assert_array_equal(bgr_to_rgb(rgb)[0, 0], [0, 0, 255])
    for bad in (b"", b"not an image", b"x" * (10 * 1024**2 + 1)):
        with pytest.raises(ValueError):
            decode_image(bad)
    stream = io.BytesIO()
    Image.new("RGB", (4097, 2)).save(stream, format="PNG")
    with pytest.raises(ValueError):
        decode_image(stream.getvalue())


def test_exif_and_animation_policy():
    stream = io.BytesIO()
    source = Image.new("RGB", (40, 20))
    exif = source.getexif()
    exif[274] = 6
    source.save(stream, format="JPEG", exif=exif)
    assert decode_image(stream.getvalue()).shape == (40, 20, 3)
    stream = io.BytesIO()
    source.save(
        stream, format="GIF", save_all=True, append_images=[Image.new("RGB", (40, 20), "red")]
    )
    with pytest.raises(ValueError):
        decode_image(stream.getvalue())


def test_accepted_hashes_checked_before_loading(tmp_path, monkeypatch):
    import json

    import model.inference as inference

    frozen = tmp_path / "freeze.json"
    frozen.write_text(
        json.dumps(
            {
                "selection_frozen": True,
                "model_sha256": inference.MODEL_SHA,
                "manifest_sha256": inference.MANIFEST_SHA,
                "threshold": 0.97,
            }
        )
    )
    (tmp_path / "classifier.joblib").write_bytes(b"not a trusted model")
    (tmp_path / "manifest.json").write_text("{}")
    monkeypatch.setattr(inference, "EXPORT", tmp_path)
    monkeypatch.setattr(inference, "FREEZE", frozen)
    with patch("model.inference.GestureArtifact.load") as loader:
        with pytest.raises(ValueError, match="checksum"):
            inference.accepted_artifact()
        loader.assert_not_called()


@pytest.mark.parametrize(
    "state,count",
    [
        ("recognized", 1),
        ("unknown", 1),
        ("invalid_landmarks", 1),
        ("no_hand", 0),
        ("multiple_hands", 2),
    ],
)
def test_inference_states_xy_overlay_and_cleanup(state, count):
    detector = Detector([hand() for _ in range(count)])
    classifier = Classifier(state)
    rgb = np.zeros((128, 128, 3), np.uint8)
    with InferenceEngine(classifier, lambda: detector) as engine:
        result, annotated = engine.process(rgb)
        assert result["state"] == state and result["hands"] == count
        assert result["processing_ms"] > 0
        assert not np.array_equal(rgb, annotated)
        if count:
            assert np.asarray(classifier.seen).shape == (count, 21, 2)
        assert engine.process(np.zeros((4, 4)))[0]["state"] == "invalid_input"
    assert detector.closed
    assert engine.process(rgb)[0]["state"] == "model_unavailable"


def test_missing_and_corrupt_accepted_artifacts():
    with patch("model.inference.accepted_artifact", side_effect=ValueError("corrupt")):
        with InferenceEngine() as engine:
            assert not engine.available
            assert (
                engine.process(np.zeros((32, 32, 3), np.uint8))[0]["state"] == "model_unavailable"
            )
    with patch("model.predict.accepted_artifact", side_effect=FileNotFoundError()):
        assert predict_gesture(np.zeros((21, 2)))["state"] == "model_unavailable"


def test_latest_frame_counters_and_session_cleanup():
    detector = Detector([hand()])

    def factory():
        return InferenceEngine(Classifier("recognized"), lambda: detector)

    slot = LiveSession(factory)
    processor = slot.create()
    frame = av.VideoFrame.from_ndarray(np.zeros((128, 128, 3), np.uint8), format="bgr24")
    result = asyncio.run(processor.recv_queued([frame] * 5))
    assert len(result) == 1
    status = slot.snapshot()
    assert status["received"] == 5 and status["processed"] == 1 and status["dropped"] == 4
    assert not any(
        isinstance(value, (np.ndarray, av.VideoFrame)) for value in vars(processor).values()
    )
    slot.close()
    slot.close()
    assert detector.closed and slot.snapshot()["ended"]
    assert processor.recv(frame) is frame
    assert slot.create() is not processor
    slot.close()


def test_real_detector_inference_contract():
    from pathlib import Path

    if not Path("assets/hand_landmarker.task").exists():
        pytest.skip("Retrieve reviewed smoke detector fixture first")
    rgb = decode_image(Path("data/samples/thumb_up.jpg").read_bytes())
    with InferenceEngine(Classifier("recognized")) as engine:
        result, annotated = engine.process(rgb)
        assert result["hands"] == 1 and result["state"] == "recognized"
        assert annotated.shape == rgb.shape


def test_overlay_does_not_mutate_input():
    rgb = np.zeros((80, 80, 3), np.uint8)
    result = {"state": "unknown", "label": None, "confidence": 0.5}
    annotated = overlay(rgb, result, [np.full((21, 2), np.nan)])
    assert not rgb.any() and annotated.any()


def test_processor_concurrency():
    from src.ui.live import GestureProcessor

    detector = Detector([])
    processor = GestureProcessor(
        lambda: InferenceEngine(Classifier("recognized"), lambda: detector)
    )
    frame = av.VideoFrame.from_ndarray(np.zeros((64, 64, 3), np.uint8), format="bgr24")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(processor.recv, [frame] * 20))
    assert len(results) == 20
    assert processor.snapshot()["received"] == processor.snapshot()["processed"] == 20
    processor.on_ended()
    assert detector.closed


def test_aggregate_display_uses_real_reports():
    test, data = benchmark()
    if test is None:
        return
    assert test["closed_set"]["accuracy"] == pytest.approx(0.9911111111)
    assert test["rejection_aware"]["unknown_acceptance_rate"] == pytest.approx(0.34)
    assert data["selected_total"] == 14400
