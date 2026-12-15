"""Sequential resumable real-data experiments; this module never loads test values."""

import hashlib
import importlib.metadata
import json
import time
import warnings
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.metrics import f1_score

from model.preprocess import FEATURE_NAMES, VERSION
from src.data.acquisition import sha256
from src.evaluation.metrics import classification, latency
from src.training.configuration import estimator, grouped_folds, validate_config
from src.training.data import LABELS, load_partition, verify_data

PRIVATE = Path("model/artifacts/m4-m5")
PUBLIC = Path("reports/metrics")


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False, default=str) + "\n")
    temporary.replace(path)


def read_json(path):
    return json.loads(path.read_text())


def now():
    return datetime.now(UTC).isoformat()


def digest_object(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def setup():
    config = validate_config(read_json(Path("configs/model-training.json")))
    report, manifests = verify_data()
    versions = {
        name: importlib.metadata.version(name)
        for name in (
            "scikit-learn",
            "numpy",
            "scipy",
            "joblib",
            "mediapipe",
            "pandas",
        )
    }
    contract = {
        "config": config,
        "dataset_archive_sha256": report["archive_sha256"],
        "data_hashes": report["artifact_sha256"],
        "feature_version": VERSION,
        "feature_names": list(FEATURE_NAMES),
        "labels": list(LABELS),
        "dependencies": versions,
        "configuration_source_sha256": sha256(Path("src/training/configuration.py")),
    }
    fingerprint = digest_object(contract)
    path = PRIVATE / "run-contract.json"
    if path.exists() and read_json(path)["fingerprint"] != fingerprint:
        raise ValueError(
            "Existing run belongs to changed data/config/environment; preserve it separately"
        )
    save_json(path, {"fingerprint": fingerprint, **contract})
    save_json(PUBLIC / "m4-training-contract.json", {"fingerprint": fingerprint, **contract})
    return config, report, manifests, fingerprint


def check_selection_open():
    if (PRIVATE / "test-access.json").exists():
        raise PermissionError(
            "Test has been accessed: model selection/tuning is permanently closed for this run"
        )


def fit_recorded(model, x, y):
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always")
        model.fit(x, y)
    return time.perf_counter() - start, [
        {"category": w.category.__name__, "message": str(w.message)} for w in observed
    ]


def experiment(name, params, phase, x, y, xv, yv, folds, fingerprint):
    identifier = f"{name}-{digest_object(params)[:12]}"
    path = PRIVATE / "checkpoints" / f"{identifier}.json"
    artifact = path.with_suffix(".joblib")
    record = (
        read_json(path)
        if path.exists()
        else {
            "id": identifier,
            "family": name,
            "requested_parameters": params,
            "phase": phase,
            "fingerprint": fingerprint,
            "started_utc": now(),
            "folds": [],
        }
    )
    if record["fingerprint"] != fingerprint:
        raise ValueError("Checkpoint fingerprint mismatch")
    if record.get("complete"):
        if sha256(artifact) != record["artifact_sha256"]:
            raise ValueError("Completed experiment artifact changed")
        print(f"reused {identifier}", flush=True)
        return record
    model = estimator(name, params)
    for index, (train, validation) in enumerate(folds):
        if index < len(record["folds"]):
            continue
        trial = clone(model)
        elapsed, observed = fit_recorded(trial, x[train], y[train])
        score = f1_score(
            y[validation], trial.predict(x[validation]), average="macro", zero_division=0
        )
        record["folds"].append(
            {
                "fold": index + 1,
                "macro_f1": float(score),
                "fit_seconds": elapsed,
                "warnings": observed,
                "training_samples": len(train),
                "validation_samples": len(validation),
            }
        )
        save_json(path, record)
        print(f"{identifier} fold {index + 1}: macro F1={score:.6f}", flush=True)
    elapsed, observed = fit_recorded(model, x, y)
    prediction = model.predict(xv)
    scores = [r["macro_f1"] for r in record["folds"]]
    record.update(
        {
            "training_seconds": elapsed,
            "cv_fit_seconds": sum(r["fit_seconds"] for r in record["folds"]),
            "cv_macro_f1_mean": float(np.mean(scores)),
            "cv_macro_f1_std": float(np.std(scores)),
            "validation": classification(yv, prediction, LABELS),
            "warnings": observed,
            "actual_parameters": model.get_params(deep=True),
            "latency": latency(model, xv),
        }
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = artifact.with_suffix(".joblib.tmp")
    joblib.dump(model, temporary, compress=3)
    temporary.replace(artifact)
    reloaded = joblib.load(artifact)  # Only our own freshly serialized trusted estimator.
    np.testing.assert_array_equal(prediction, reloaded.predict(xv))
    if hasattr(model, "predict_proba"):
        np.testing.assert_array_equal(model.predict_proba(xv), reloaded.predict_proba(xv))
    record.update(
        {
            "artifact_sha256": sha256(artifact),
            "artifact_bytes": artifact.stat().st_size,
            "complete": True,
            "completed_utc": now(),
            "roundtrip": "PASS",
        }
    )
    save_json(path, record)
    print(
        f"completed {identifier}: validation macro F1={record['validation']['macro_f1']:.6f}",
        flush=True,
    )
    return record


def train():
    check_selection_open()
    config, report, manifests, fingerprint = setup()
    x, y = load_partition("train", report)
    xv, yv = load_partition("val", report)
    groups = np.array([r["subject"] for r in manifests["train"]])
    folds = grouped_folds(x, y, groups)
    fold_report = [
        {
            "fold": i + 1,
            "training_samples": len(t),
            "validation_samples": len(v),
            "training_subjects": len(set(groups[t])),
            "validation_subjects": len(set(groups[v])),
            "subject_overlap": 0,
            "training_class_counts": {c: int(np.sum(y[t] == c)) for c in LABELS},
            "validation_class_counts": {c: int(np.sum(y[v] == c)) for c in LABELS},
        }
        for i, (t, v) in enumerate(folds)
    ]
    save_json(PUBLIC / "m4-grouped-folds.json", fold_report)
    results = []
    for name, params in config["candidates"].items():
        results.append(experiment(name, params, "baseline", x, y, xv, yv, folds, fingerprint))
        save_json(PUBLIC / "m4-experiments.json", results)
        checkpoint(results)
    ranked = sorted(
        [r for r in results if r["family"] != "dummy"],
        key=lambda r: (-r["validation"]["macro_f1"], -r["cv_macro_f1_mean"], r["artifact_bytes"]),
    )
    families = [r["family"] for r in ranked[: config["tune_top"]]]
    for name in families:
        for changes in config["search"][name]:
            params = {**config["candidates"][name], **changes}
            results.append(
                experiment(name, params, "bounded_search", x, y, xv, yv, folds, fingerprint)
            )
            save_json(PUBLIC / "m4-experiments.json", results)
            checkpoint(results)
    save_json(
        PUBLIC / "m4-training-summary.json",
        {
            "completed": True,
            "fingerprint": fingerprint,
            "experiments": len(results),
            "tuned_families": families,
            "test_values_accessed": False,
            "fit_seconds_total": sum(r["training_seconds"] + r["cv_fit_seconds"] for r in results),
            "optional_hist_gradient_boosting": "deferred; five candidates and top-two searches",
        },
    )
    return results


def checkpoint(results):
    save_json(
        PRIVATE / "resume.json",
        {
            "completed_experiments": [
                {"id": r["id"], "sha256": r["artifact_sha256"]} for r in results
            ],
            "branch": "feature/m4-m5-model-training",
            "base_commit": "cf8f1f648ad9b259cfc6b212da299a883f0212b7",
            "selection_frozen": (PRIVATE / "freeze.json").exists(),
            "test_accessed": (PRIVATE / "test-access.json").exists(),
            "exact_next_command": "python -m scripts.train_models train",
        },
    )
