"""Render aggregate existing experiments; never fit or reevaluate the test model."""

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import log_loss

from src.data.acquisition import sha256
from src.training.data import LABELS, load_partition, verify_data
from src.training.experiments import PRIVATE, PUBLIC, read_json, save_json
from src.training.finalization import EXPORT


def reports():
    rows = read_json(PUBLIC / "m4-experiments.json")
    freeze = read_json(PUBLIC / "m5-freeze.json")
    test = read_json(PUBLIC / "m5-test-evaluation.json")
    output = Path("reports/figures")
    table = pd.DataFrame(
        [
            dict(
                experiment=r["id"],
                family=r["family"],
                phase=r["phase"],
                cv_f1=r["cv_macro_f1_mean"],
                cv_std=r["cv_macro_f1_std"],
                accuracy=r["validation"]["accuracy"],
                precision=r["validation"]["macro_precision"],
                recall=r["validation"]["macro_recall"],
                f1=r["validation"]["macro_f1"],
                fit_seconds=r["training_seconds"],
                cv_seconds=r["cv_fit_seconds"],
                median_latency_ms=r["latency"]["median_ms"],
                artifact_bytes=r["artifact_bytes"],
            )
            for r in rows
        ]
    )
    table.to_csv(PUBLIC / "m4-model-comparison.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    table.plot.bar(x="experiment", y=["cv_f1", "f1"], ax=axes[0], rot=70)
    table.plot.bar(x="experiment", y=["fit_seconds", "cv_seconds"], ax=axes[1], rot=70)
    axes[0].set_ylabel("Macro F1")
    axes[1].set_ylabel("Seconds")
    fig.tight_layout()
    fig.savefig(output / "m4-comparison-time.png")
    plt.close(fig)
    baseline = [r for r in rows if r["phase"] == "baseline" and r["family"] != "dummy"]
    fig, axes = plt.subplots(2, 2, figsize=(13, 12))
    for ax, row in zip(axes.ravel(), baseline, strict=True):
        ax.imshow(row["validation"]["normalized_confusion_matrix"], vmin=0, vmax=1)
        ax.set_title(row["family"] + " validation")
        ax.set_xticks(range(9), LABELS, rotation=60)
        ax.set_yticks(range(9), LABELS)
    fig.tight_layout()
    fig.savefig(output / "m4-validation-confusions.png")
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    for ax, key, title in zip(
        axes,
        ("confusion_matrix", "normalized_confusion_matrix"),
        ("Test counts", "Test row-normalized"),
        strict=True,
    ):
        matrix = np.array(test["closed_set"][key])
        ax.imshow(matrix)
        for i in range(9):
            for j in range(9):
                ax.text(
                    j,
                    i,
                    f"{matrix[i, j]:.2f}" if "normalized" in key else str(matrix[i, j]),
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="red",
                )
        ax.set_xticks(range(9), LABELS, rotation=60)
        ax.set_yticks(range(9), LABELS)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
        ax.set_title(title)
    fig.tight_layout()
    fig.savefig(output / "m5-test-confusions.png")
    plt.close(fig)
    # Calibration comparisons use validation only, never another test prediction.
    report, _ = verify_data()
    xv, yv = load_partition("val", report)
    calibration = []
    for row in read_json(PUBLIC / "m4-calibrated-finalists.json"):
        model = joblib.load(PRIVATE / "checkpoints" / (row["id"] + "-calibrated.joblib"))
        p = model.predict_proba(xv)
        truth = (yv[:, None] == np.array(LABELS)[None, :]).astype(float)
        calibration.append(
            {
                "family": row["family"],
                "validation_log_loss": float(log_loss(yv, p, labels=LABELS)),
                "multiclass_brier_sum": float(np.mean(np.sum((p - truth) ** 2, axis=1))),
            }
        )
    save_json(PUBLIC / "m5-calibration-quality.json", calibration)
    artifact = joblib.load(EXPORT / "classifier.joblib")
    base = artifact.calibrated_classifiers_[0].estimator
    state = {name: sorted(vars(step)) for name, step in base.steps}
    audit = {
        "selected_family": freeze["selected"]["family"],
        "selected_state_keys": state,
        "model_sha256": sha256(EXPORT / "classifier.joblib"),
        "stored_training_rows_found": False,
        "support_vectors_found": False,
        "retained": "scaler statistics, 9x52 coefficients, intercepts, sigmoid parameters",
        "publication": "PRIVATE; conditional custom-license path, no author permission claimed",
        "alternative": "publish source and hashes; generate locally with documented commands",
    }
    assert "support_vectors_" not in json.dumps(state)
    save_json(PUBLIC / "m5-artifact-review.json", audit)
    matrix = np.array(test["closed_set"]["confusion_matrix"])
    errors = sorted(
        [
            {"actual": LABELS[i], "predicted": LABELS[j], "count": int(matrix[i, j])}
            for i in range(9)
            for j in range(9)
            if i != j and matrix[i, j]
        ],
        key=lambda r: -r["count"],
    )
    save_json(
        PUBLIC / "m5-error-analysis.json",
        {
            "errors": errors,
            "total": int(matrix.sum() - matrix.trace()),
            "scope": "aggregate class confusions; no original test images inspected",
        },
    )
    print(table[["family", "phase", "cv_f1", "f1"]].to_string(index=False))


if __name__ == "__main__":
    reports()
