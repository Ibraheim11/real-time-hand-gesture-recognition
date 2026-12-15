from types import SimpleNamespace as NS

import pytest

from model.cloud_demo import LABELS, DemoEngine, asset, prediction


def detection(count, label="Thumb_Up", score=0.9):
    return NS(
        hand_landmarks=[[] for _ in range(count)],
        gestures=[[NS(category_name=label, score=score)] for _ in range(count)],
    )


@pytest.mark.parametrize("count,state", [(0, "no_hand"), (2, "multiple_hands")])
def test_hand_states(count, state):
    assert prediction(detection(count))["state"] == state


@pytest.mark.parametrize("label", LABELS)
def test_supported_demo_labels(label):
    result = prediction(detection(1, label))
    assert result["state"] == "recognized" and result["label"] == label


@pytest.mark.parametrize("label,score", [("None", 0.99), ("rock", 0.99), ("Thumb_Up", 0.1)])
def test_demo_does_not_fabricate_classes(label, score):
    assert prediction(detection(1, label, score))["state"] == "unknown"


def test_demo_never_loads_academic_artifact(monkeypatch):
    def forbidden():
        raise AssertionError("Academic artifact access")

    monkeypatch.setattr("model.inference.accepted_artifact", forbidden)
    with DemoEngine(recognizer=NS(close=lambda: None)) as engine:
        assert engine.available


def test_corrupt_demo_asset_fails_closed(tmp_path):
    path = tmp_path / "bad.task"
    path.write_bytes(b"wrong")
    with pytest.raises(ValueError, match="checksum"):
        asset(path)
