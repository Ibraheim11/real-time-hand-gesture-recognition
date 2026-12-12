"""Synthetic infrastructure checks; never require project data or a trained artifact."""

import json

import joblib
import numpy as np
import pytest
import sklearn
from sklearn.ensemble import RandomForestClassifier

from model.preprocess import FEATURE_NAMES, VERSION, features
from model.runtime import GestureArtifact
from src.data.acquisition import sha256
from src.evaluation.metrics import choose_threshold, rejection_metrics
from src.training.configuration import estimator, grouped_folds, validate_config
from src.training.data import LABELS, load_partition, validate_matrix
from src.training.experiments import check_selection_open


def test_configuration_and_fold_isolation():
    config = json.loads(open("configs/model-training.json").read())
    validate_config(config)
    for field, value in (
        ("seed", 1),
        ("feature_dimension", 51),
        ("selection_metric", "test_macro_f1"),
    ):
        with pytest.raises(ValueError):
            validate_config({**config, field: value})
    y = np.repeat(LABELS, 24)
    groups = np.repeat(np.arange(len(y) // 2), 2)
    x = np.zeros((len(y), 52))
    a, b = grouped_folds(x, y, groups), grouped_folds(x, y, groups)
    for (t, v), (t2, v2) in zip(a, b, strict=True):
        assert not set(groups[t]) & set(groups[v])
        assert set(y[t]) == set(y[v]) == set(LABELS)
        np.testing.assert_array_equal(v, v2)
        np.testing.assert_array_equal(t, t2)
    assert estimator("svm", config["candidates"]["svm"]).named_steps["svc"].probability is False
    assert (
        not estimator("mlp", config["candidates"]["mlp"])
        .named_steps["mlpclassifier"]
        .early_stopping
    )


def test_test_access_gates(tmp_path, monkeypatch):
    with pytest.raises(PermissionError):
        load_partition("test", {})
    monkeypatch.setattr("src.training.experiments.PRIVATE", tmp_path)
    check_selection_open()
    (tmp_path / "test-access.json").write_text("{}")
    with pytest.raises(PermissionError):
        check_selection_open()


@pytest.mark.parametrize("bad", [np.zeros((2, 51)), np.zeros(52), np.full((2, 52), np.nan)])
def test_invalid_matrix(bad):
    with pytest.raises(ValueError):
        validate_matrix(bad)


def test_trusted_artifact_and_states(tmp_path):
    x = np.random.default_rng(42).normal(size=(90, 52)).astype(np.float32)
    model = RandomForestClassifier(n_estimators=5, n_jobs=1, random_state=42).fit(x, LABELS * 10)
    path = tmp_path / "private"
    path.mkdir()
    joblib.dump(model, path / "classifier.joblib")
    manifest = dict(
        feature_version=VERSION,
        feature_dimension=52,
        feature_names=list(FEATURE_NAMES),
        labels=list(LABELS),
        threshold=0.0,
        sklearn_version=sklearn.__version__,
        model_sha256=sha256(path / "classifier.joblib"),
    )
    (path / "manifest.json").write_text(json.dumps(manifest))
    runtime = GestureArtifact.load(path, trusted_root=tmp_path)
    again = GestureArtifact.load(path, trusted_root=tmp_path)
    np.testing.assert_array_equal(runtime.probabilities(x), again.probabilities(x))
    np.testing.assert_array_equal(model.predict_proba(x), runtime.probabilities(x))
    assert tuple(runtime.model.classes_) == LABELS
    with pytest.raises(ValueError):
        runtime.probabilities(x, feature_version="wrong")
    with pytest.raises(ValueError):
        GestureArtifact.load(path, trusted_root=path / "other")
    with pytest.raises(FileNotFoundError):
        GestureArtifact.load(path / "missing", trusted_root=tmp_path)
    for field, value in (
        ("labels", list(reversed(LABELS))),
        ("feature_dimension", 51),
        ("feature_version", "wrong"),
        ("threshold", 2),
    ):
        with pytest.raises(ValueError):
            GestureArtifact(model, {**manifest, field: value})
    points = np.random.default_rng(42).uniform(0.2, 0.8, (21, 2))
    assert runtime.predict_hands([])["state"] == "no_hand"
    assert runtime.predict_hands([points, points])["state"] == "multiple_hands"
    assert runtime.predict_hands([np.zeros((21, 2))])["state"] == "invalid_landmarks"
    result = runtime.predict_hands([points])
    p = model.predict_proba(features(points)[None, :])[0]
    assert result["state"] == "recognized" and result["label"] == LABELS[p.argmax()]
    assert result["confidence"] == float(p.max())
    assert (
        GestureArtifact(model, {**manifest, "threshold": 1.0}).predict_hands([points])["state"]
        == "unknown"
    )
    with (path / "classifier.joblib").open("ab") as target:
        target.write(b"corruption")
    with pytest.raises(ValueError, match="checksum"):
        GestureArtifact.load(path, trusted_root=tmp_path)


def test_rejection_denominators():
    p = np.array([[0.9, 0.1], [0.4, 0.6], [0.8, 0.2], [0.49, 0.51]])
    y, labels = np.array(["a", "b", "a", "b"]), np.array(["a", "b"])
    t = choose_threshold(p, 0.95, np.array([[0.5, 0.5]]))
    assert np.mean(p.max(1) >= t) >= 0.95
    r = rejection_metrics(y, p, labels, 0.8, np.array([[0.5, 0.5]]))
    assert r["coverage"] == 0.5 and r["accepted_sample_accuracy"] == 1
    assert r["all_known_samples_correct_and_accepted"] == 0.5
    assert r["unknown_rejection_rate"] == 1
