"""Grouped calibration, validation-only policy freeze, and private export."""

import time
import warnings

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV

from model.preprocess import FEATURE_NAMES, VERSION
from model.runtime import GestureArtifact
from src.data.acquisition import sha256
from src.evaluation.metrics import choose_threshold, classification, latency, rejection_metrics
from src.training.configuration import estimator, grouped_folds
from src.training.data import LABELS, load_partition
from src.training.experiments import (
    PRIVATE,
    PUBLIC,
    check_selection_open,
    now,
    read_json,
    save_json,
    setup,
)
from src.training.negatives import negatives

EXPORT = PRIVATE / "export"


def freeze():
    frozen_path = PRIVATE / "freeze.json"
    if frozen_path.exists():
        existing = read_json(frozen_path)
        if sha256(EXPORT / "classifier.joblib") != existing["model_sha256"]:
            raise ValueError("Frozen model changed")
        if sha256(EXPORT / "manifest.json") != existing["manifest_sha256"]:
            raise ValueError("Frozen policy changed")
        print("reused immutable model/policy freeze", flush=True)
        return existing
    check_selection_open()
    config, report, manifests, fingerprint = setup()
    summary = read_json(PUBLIC / "m4-training-summary.json")
    if not summary["completed"] or summary["fingerprint"] != fingerprint:
        raise ValueError("Completed matching model comparison required")
    results = read_json(PUBLIC / "m4-experiments.json")
    ranked = sorted(
        [r for r in results if r["family"] != "dummy"],
        key=lambda r: (-r["validation"]["macro_f1"], -r["cv_macro_f1_mean"], r["artifact_bytes"]),
    )
    finalists, seen = [], set()
    for row in ranked:
        if row["family"] not in seen:
            finalists.append(row)
            seen.add(row["family"])
        if len(finalists) == 3:
            break
    x, y = load_partition("train", report)
    xv, yv = load_partition("val", report)
    groups = np.array([r["subject"] for r in manifests["train"]])
    folds = grouped_folds(x, y, groups)
    calibrated_results = []
    for row in finalists:
        model_path = PRIVATE / "checkpoints" / (row["id"] + "-calibrated.joblib")
        result_path = model_path.with_suffix(".json")
        if result_path.exists():
            result = read_json(result_path)
            if result["fingerprint"] != fingerprint or sha256(model_path) != result["sha256"]:
                raise ValueError("Calibration checkpoint changed")
            calibrated_results.append(result)
            continue
        model = CalibratedClassifierCV(
            estimator=clone(estimator(row["family"], row["requested_parameters"])),
            method="sigmoid",
            cv=folds,
            ensemble=False,
            n_jobs=1,
        )
        start = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            model.fit(x, y)
        elapsed = time.perf_counter() - start
        if tuple(model.classes_) != LABELS:
            raise ValueError("Calibrated class mapping changed")
        validation = classification(yv, model.predict(xv), LABELS)
        joblib.dump(model, model_path, compress=3)
        result = {
            "id": row["id"],
            "family": row["family"],
            "parameters": row["requested_parameters"],
            "fingerprint": fingerprint,
            "sha256": sha256(model_path),
            "fit_seconds": elapsed,
            "validation": validation,
            "bytes": model_path.stat().st_size,
            "warnings": [
                {"category": w.category.__name__, "message": str(w.message)} for w in caught
            ],
            "calibration": "sigmoid on training-only subject-grouped OOF responses; ensemble=False",
        }
        save_json(result_path, result)
        calibrated_results.append(result)
        save_json(PUBLIC / "m4-calibrated-finalists.json", calibrated_results)
        print(
            f"calibrated {row['family']}: validation macro F1={validation['macro_f1']:.6f}",
            flush=True,
        )
    # Pre-test rule: within 0.002 macro F1 of best, prefer no stored examples,
    # then the smallest artifact. A few validation errors do not justify row retention.
    peak = max(r["validation"]["macro_f1"] for r in calibrated_results)
    eligible = [r for r in calibrated_results if r["validation"]["macro_f1"] >= peak - 0.002]
    best = min(eligible, key=lambda r: (r["family"] == "svm", r["bytes"]))
    selected_path = PRIVATE / "checkpoints" / (best["id"] + "-calibrated.joblib")
    model = joblib.load(selected_path)
    probability = model.predict_proba(xv)
    negative_x, negative_info = negatives("val", config, manifests)
    negative_probability = model.predict_proba(negative_x) if len(negative_x) else None
    threshold = choose_threshold(
        probability, config["minimum_known_validation_coverage"], negative_probability
    )
    policy_result = rejection_metrics(
        yv,
        probability,
        LABELS,
        threshold,
        negative_probability,
    )
    EXPORT.mkdir(parents=True, exist_ok=True)
    artifact = EXPORT / "classifier.joblib"
    joblib.dump(model, artifact, compress=3)
    manifest = {
        "schema": "route-gesture-model-v1",
        "model_sha256": sha256(artifact),
        "feature_version": VERSION,
        "feature_dimension": 52,
        "feature_names": list(FEATURE_NAMES),
        "labels": list(LABELS),
        "threshold": threshold,
        "sklearn_version": read_json(PRIVATE / "run-contract.json")["dependencies"]["scikit-learn"],
        "family": best["family"],
        "parameters": best["parameters"],
        "calibration": best["calibration"],
        "created_utc": now(),
        "seed": 42,
        "dataset_archive_sha256": report["archive_sha256"],
        "data_artifact_sha256": report["artifact_sha256"],
        "training_fingerprint": fingerprint,
        "dependencies": read_json(PRIVATE / "run-contract.json")["dependencies"],
        "publication": "PRIVATE; artifact review required; never load untrusted joblib",
    }
    save_json(EXPORT / "manifest.json", manifest)
    save_json(EXPORT / "label-mapping.json", {str(i): label for i, label in enumerate(LABELS)})
    save_json(
        EXPORT / "feature-schema.json",
        {"version": VERSION, "dimension": 52, "names": FEATURE_NAMES},
    )
    save_json(
        EXPORT / "confidence.json",
        {
            "threshold": threshold,
            "score": "grouped-OOF sigmoid probability",
            "method": "maximize negative rejection; >=95% known coverage; lowest tied threshold",
            "validation": policy_result,
            "open_set_guarantee": False,
        },
    )
    runtime = GestureArtifact.load(EXPORT)
    np.testing.assert_array_equal(model.predict(xv), runtime.model.predict(xv))
    np.testing.assert_array_equal(probability, runtime.probabilities(xv))
    frozen = {
        "selection_frozen": True,
        "frozen_utc": now(),
        "fingerprint": fingerprint,
        "model_sha256": sha256(artifact),
        "manifest_sha256": sha256(EXPORT / "manifest.json"),
        "selected": best,
        "threshold": threshold,
        "validation_rejection": policy_result,
        "negative_validation": negative_info,
        "artifact_bytes": artifact.stat().st_size,
        "roundtrip_predictions_and_probabilities": "identical on all 1350 validation samples",
        "latency": latency(model, xv),
        "test_feature_values_accessed": False,
        "selection_rule": "within 0.002 best validation F1: avoid support rows, then smallest",
    }
    save_json(frozen_path, frozen)
    save_json(PUBLIC / "m5-freeze.json", frozen)
    save_json(
        PRIVATE / "resume.json",
        {
            "selection_frozen": True,
            "test_accessed": False,
            "model_sha256": frozen["model_sha256"],
            "exact_next_command": "python -m scripts.train_models evaluate",
        },
    )
    print(
        {
            "frozen": True,
            "selected": best["family"],
            "threshold": threshold,
            "validation_macro_f1": best["validation"]["macro_f1"],
            "test_accessed": False,
        },
        flush=True,
    )
    return frozen
