"""Verify accepted data without exposing final test feature values to selection."""

import json
from pathlib import Path

import numpy as np

from model.preprocess import FEATURE_NAMES, VERSION, features
from src.data.acquisition import sha256
from src.data.annotations import CLASSES, SPLITS
from src.data.pipeline import assert_isolation

DATA = Path("data/processed/hagrid-v2-1m")
LABELS = tuple(sorted(CLASSES))


def verify_data():
    report = json.loads(Path("reports/metrics/m2-validation.json").read_text())
    if report["status"] != "PASS_M2_M3_DATA_READY":
        raise ValueError("Accepted M2/M3 data readiness marker required")
    if report["feature_version"] != VERSION or report["feature_dimensionality"] != 52:
        raise ValueError("Accepted feature contract changed")
    for name, digest in report["artifact_sha256"].items():
        if sha256(DATA / name) != digest:
            raise ValueError(f"Accepted data artifact hash mismatch: {name}")
    manifests = {s: json.loads((DATA / f"{s}-manifest.json").read_text()) for s in SPLITS}
    assert_isolation(manifests)
    for split, count in (("train", 10800), ("val", 1350), ("test", 2250)):
        if len(manifests[split]) != count:
            raise ValueError("Accepted sample count changed")
    return report, manifests


def load_partition(split, report, *, frozen=None):
    if split not in SPLITS:
        raise ValueError("Unknown partition")
    if split == "test" and (not frozen or not frozen.get("selection_frozen")):
        raise PermissionError("Final test values are inaccessible before model/policy freeze")
    path = DATA / f"{split}-features.npz"
    if sha256(path) != report["artifact_sha256"][path.name]:
        raise ValueError("Partition hash mismatch")
    with np.load(path, allow_pickle=False) as payload:
        x, y = payload["features"].copy(), payload["labels"].copy()
        if payload["version"].item() != VERSION or tuple(payload["names"]) != FEATURE_NAMES:
            raise ValueError("Partition feature schema mismatch")
    validate_matrix(x)
    if set(y) != set(LABELS):
        raise ValueError("Partition class mapping mismatch")
    if split != "test":
        with np.load(DATA / f"{split}-pending.npz", allow_pickle=False) as raw:
            np.testing.assert_array_equal(features(raw["landmarks"][0]), x[0])
    return x, y


def validate_matrix(x):
    if not isinstance(x, np.ndarray) or x.ndim != 2 or x.shape[1] != 52:
        raise ValueError("Expected a matrix with 52 features")
    if not np.isfinite(x).all():
        raise ValueError("Features must be finite")
