"""Synthetic regression boundaries, without academic model access."""

from types import SimpleNamespace as NS
from unittest.mock import Mock

import av
import numpy as np
import pytest

from model.inference import InferenceEngine
from src.cloud import detector_asset
from src.ui.analytics import SessionStats
from src.ui.session import LiveSession

RGB = np.zeros((40, 40, 3), np.uint8)
GOOD = {"state": "recognized", "label": "like", "confidence": 0.99}


def engine():
    detector = Mock()
    detector.detect.return_value = NS(hand_landmarks=[])
    classifier = Mock()
    classifier.predict_hands.return_value = GOOD
    return InferenceEngine(classifier, lambda: detector)


@pytest.mark.parametrize("stage", ["detector", "classifier", "render"])
def test_boundary_failures(stage, monkeypatch):
    with engine() as subject:
        failure = Mock(side_effect=RuntimeError("internal details"))
        if stage == "detector":
            subject._detector.detect = failure
        elif stage == "classifier":
            subject.artifact.predict_hands = failure
        else:
            monkeypatch.setattr("model.inference.overlay", failure)
        result, output = subject.process(RGB)
        assert result["state"] == stage + "_error"
        assert result["label"] is result["confidence"] is None
        assert "internal" not in result["message"]
        assert np.array_equal(output, RGB)


def test_local_corrupt_detector(tmp_path, monkeypatch):
    monkeypatch.delenv("GESTUREAI_CLOUD", raising=False)
    path = tmp_path / "invalid.task"
    path.write_bytes(b"bad")
    opener = Mock()
    with pytest.raises(ValueError, match="checksum"):
        detector_asset(path, opener)
    opener.assert_not_called()


def test_restart_invalid_and_factory_retry():
    factory = Mock(side_effect=[RuntimeError(), engine(), engine()])
    session = LiveSession(factory)
    p = session.create()
    frame = av.VideoFrame.from_ndarray(RGB, format="bgr24")
    p.recv(frame)
    assert session.snapshot()["state"] == "model_unavailable"
    p.recv(frame)
    assert session.snapshot()["label"] == "like"
    p.recv(object())
    assert session.snapshot()["state"] == "invalid_input"
    assert session.snapshot()["label"] is None
    p.recv(frame)
    session.close()
    end = session.snapshot()
    assert end["ended"] and end["state"] == "stopped"
    assert end["label"] is end["confidence"] is None
    assert p.recv(frame) is frame and p.snapshot() == end
    p = session.create()
    assert session.snapshot()["received"] == 0
    p.recv(frame)
    session.configure("like", reset=True)
    assert session.snapshot()["history"] == []
    assert session.snapshot()["processed"] == 0
    session.close()


def test_academic_hold_gap_release_and_bounds():
    stats = SessionStats("like")
    for t in [0, 0.25, 2, 2.5, 3, 4, 4.5, 5]:
        stats.observe(GOOD, t)
    assert stats.successes == 1 and stats.attempts == 2
    stats.observe({"state": "multiple_hands"}, 5.1)
    for t in [6, 6.5, 7]:
        stats.observe(GOOD, t)
    assert stats.successes == 2
    for t in range(8, 100):
        stats.observe({"state": "unknown"}, t)
        stats.observe(GOOD, t + 0.5)
    assert len(stats.history) == 10 and len(stats.recent) == 12
    assert stats.snapshot()["rejected"] == 93
    assert stats.snapshot()["stability"] == 0.5
