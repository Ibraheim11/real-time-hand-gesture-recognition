"""Synthetic infrastructure fixtures, not measurements of dataset quality."""

import io
import json
import zipfile

import numpy as np
import pytest

from model.preprocess import FEATURE_NAMES, features
from src.data.acquisition import validate_zip
from src.data.annotations import records, validate_record
from src.data.pipeline import assert_isolation, priority
from src.features.geometry import features as training_features


@pytest.fixture
def points():
    return np.random.default_rng(42).uniform(0.25, 0.75, (21, 2))


def test_feature_contract_and_invariances(points):
    result = features(points)
    assert result.shape == (52,) and len(FEATURE_NAMES) == 52
    assert result.dtype == np.float32
    np.testing.assert_array_equal(result, training_features(points))
    np.testing.assert_array_equal(result, features(points.copy()))
    np.testing.assert_allclose(result, features(points + [4, -3]), atol=1e-6)
    np.testing.assert_allclose(result, features(points * 7), atol=1e-6)
    np.testing.assert_array_equal(result[:2], [0, 0])


def test_mirror_policy(points):
    mirrored = points.copy()
    mirrored[:, 0] = 1 - mirrored[:, 0]
    expected = features(points).copy()
    expected[:42:2] *= -1
    np.testing.assert_allclose(features(mirrored), expected, atol=1e-6)


@pytest.mark.parametrize(
    "bad",
    [
        [],
        np.zeros((21, 3)),
        np.zeros((20, 2)),
        np.full((21, 2), np.nan),
        np.full((21, 2), np.inf),
        np.zeros((21, 2)),
    ],
)
def test_invalid_geometry(bad):
    with pytest.raises(ValueError):
        features(bad)


def test_incremental_unicode_parser():
    payload = {"image": {"user_id": "subject-é", "value": list(range(10000))}, "b": {}}
    assert list(records(io.BytesIO(json.dumps(payload).encode()))) == list(payload.items())
    assert list(records(io.BytesIO(b"{}"))) == []


@pytest.mark.parametrize("payload", [b'{"a":', b'{"a": 1} garbage', b'{"a" 1}', b"[]"])
def test_parser_rejects_corruption(payload):
    with pytest.raises(ValueError):
        list(records(io.BytesIO(payload)))


def test_single_hand_alignment(points):
    record = dict(
        user_id="s", labels=["like"], bboxes=[[0, 0, 1, 1]], hand_landmarks=[points.tolist()]
    )
    assert validate_record(record, "like")[0] is None
    record["hand_landmarks"].append(points.tolist())
    assert validate_record(record, "like")[0] == "multi_hand_or_alignment_ambiguity"
    record["hand_landmarks"] = []
    assert validate_record(record, "like")[0] == "missing_landmarks"
    record["hand_landmarks"] = [points.tolist()]
    record["labels"] = ["no_gesture"]
    assert validate_record(record, "like")[0] == "label_mismatch"


def test_split_checks_detect_each_leakage_type():
    original = {
        s: [dict(subject=s, sample=s, raw_hash=s, feature_hash=s)] for s in ("train", "val", "test")
    }
    assert_isolation(original)
    for field in ("subject", "sample", "raw_hash", "feature_hash"):
        changed = {s: [dict(row) for row in rows] for s, rows in original.items()}
        changed["test"][0][field] = "train"
        with pytest.raises(ValueError, match=field):
            assert_isolation(changed)


@pytest.mark.parametrize("name", ["../escape", "/absolute", "C:/absolute", "a\\b"])
def test_archive_path_validation(name):
    source = io.BytesIO()
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("a_b" if name == "a\\b" else name, "fixture")
    # Windows ZipInfo normalizes separators while writing; craft the actual wire
    # filename in both local and central headers to test hostile input on every OS.
    if name == "a\\b":
        source = io.BytesIO(source.getvalue().replace(b"a_b", b"a\\b"))
    else:
        source.seek(0)
    with zipfile.ZipFile(source) as archive, pytest.raises(ValueError, match="Unsafe"):
        validate_zip(archive)


def test_sampling_is_order_independent():
    names = ["c", "b", "a"]
    assert sorted(names, key=priority) == sorted(reversed(names), key=priority)
