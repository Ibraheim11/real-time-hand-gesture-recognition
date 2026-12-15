"""One frozen final-test evaluation with a durable, honest access ledger."""

import json
import os

import numpy as np

from model.runtime import GestureArtifact
from src.data.acquisition import sha256
from src.evaluation.metrics import classification, latency, rejection_metrics
from src.training.data import LABELS, load_partition, verify_data
from src.training.experiments import PRIVATE, PUBLIC, now, read_json, save_json
from src.training.finalization import EXPORT
from src.training.negatives import negatives


def _claim_access(path, record):
    """Reserve a new run exclusively before reading any held-out feature values."""
    try:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError as error:
        raise PermissionError("Evaluation already claimed. Preserve the ledger.") from error


def evaluate():
    frozen = read_json(PRIVATE / "freeze.json")
    if not frozen["selection_frozen"]:
        raise PermissionError("Freeze the estimator and policy first")
    if (
        sha256(EXPORT / "classifier.joblib") != frozen["model_sha256"]
        or sha256(EXPORT / "manifest.json") != frozen["manifest_sha256"]
    ):
        raise ValueError("Frozen estimator or policy changed")
    ledger_path = PRIVATE / "test-access.json"
    result_path = PUBLIC / "m5-test-evaluation.json"
    if ledger_path.exists():
        ledger = read_json(ledger_path)
        if ledger.get("completed") and sha256(result_path) == ledger["result_sha256"]:
            print("reused completed final evaluation; no further test predictions", flush=True)
            return read_json(result_path)
        raise PermissionError(
            "Interrupted test exposure recorded; disclose reason before any repeated evaluation"
        )
    report, manifests = verify_data()
    model = GestureArtifact.load(EXPORT)
    ledger = {
        "first_access_utc": now(),
        "selection_frozen_before_access": True,
        "model_sha256": frozen["model_sha256"],
        "manifest_sha256": frozen["manifest_sha256"],
        "evaluation_runs_started": 1,
        "completed": False,
    }
    _claim_access(ledger_path, ledger)
    x, y = load_partition("test", report, frozen=frozen)
    probabilities = model.probabilities(x)
    prediction = np.asarray(LABELS)[probabilities.argmax(1)]
    config = read_json(PRIVATE / "run-contract.json")["config"]
    negative_x, negative_info = negatives("test", config, manifests, frozen=frozen)
    negative_prob = model.probabilities(negative_x) if len(negative_x) else None
    result = {
        "selection_frozen_before_access": True,
        "model_sha256": frozen["model_sha256"],
        "manifest_sha256": frozen["manifest_sha256"],
        "test_artifact_sha256": report["artifact_sha256"]["test-features.npz"],
        "test_samples": len(y),
        "labels": list(LABELS),
        "closed_set": classification(y, prediction, LABELS),
        "rejection_aware": rejection_metrics(
            y, probabilities, LABELS, frozen["threshold"], negative_prob
        ),
        "negative_evaluation": negative_info,
        "latency": latency(model.model, x),
        "artifact_bytes": (EXPORT / "classifier.joblib").stat().st_size,
        "evaluation_runs_started": 1,
        "completed_utc": now(),
        "limitation": "stored landmarks; webcam and reliable open-set recognition unverified",
    }
    save_json(result_path, result)
    save_json(EXPORT / "evaluation.json", result)
    save_json(
        EXPORT / "checksums.json",
        {
            p.name: sha256(p)
            for p in sorted(EXPORT.iterdir())
            if p.is_file() and p.name != "checksums.json"
        },
    )
    ledger.update({"completed": True, "completed_utc": now(), "result_sha256": sha256(result_path)})
    save_json(ledger_path, ledger)
    save_json(PUBLIC / "m5-test-access.json", ledger)
    save_json(
        PRIVATE / "resume.json",
        {
            "selection_frozen": True,
            "test_accessed": True,
            "completed": True,
            "model_sha256": frozen["model_sha256"],
            "exact_next_command": "python -m scripts.model_reports",
        },
    )
    print(
        {
            "test_macro_f1": result["closed_set"]["macro_f1"],
            "accuracy": result["closed_set"]["accuracy"],
            "coverage": result["rejection_aware"]["coverage"],
        }
    )
    return result
