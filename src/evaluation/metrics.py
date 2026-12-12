"""Aggregate metrics, rejection denominators, and classifier-only timing."""

import time

import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.metrics import precision_recall_fscore_support as prfs


def classification(y, prediction, labels):
    precision, recall, macro, _ = prfs(
        y, prediction, labels=labels, average="macro", zero_division=0
    )
    weighted = prfs(y, prediction, labels=labels, average="weighted", zero_division=0)[2]
    matrix = confusion_matrix(y, prediction, labels=labels)
    return {
        "accuracy": float(accuracy_score(y, prediction)),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(macro),
        "weighted_f1": float(weighted),
        "classification_report": classification_report(
            y, prediction, labels=labels, output_dict=True, zero_division=0
        ),
        "confusion_matrix": matrix.tolist(),
        "normalized_confusion_matrix": (
            matrix / np.maximum(matrix.sum(1, keepdims=True), 1)
        ).tolist(),
    }


def latency(model, x):
    # Warmed single-sample classifier calls; excludes detector, feature extraction and browser.
    for row in x[:5]:
        model.predict(row[None, :])
    times = []
    for i in range(100):
        start = time.perf_counter_ns()
        model.predict(x[i % len(x)][None, :])
        times.append((time.perf_counter_ns() - start) / 1e6)
    return {
        "median_ms": float(np.median(times)),
        "p95_ms": float(np.percentile(times, 95)),
        "calls": len(times),
        "scope": "warm single-sample classifier predict only",
    }


def rejection_metrics(y, probabilities, labels, threshold, unknown_probabilities=None):
    prediction = np.asarray(labels)[probabilities.argmax(1)]
    accepted = probabilities.max(1) >= threshold
    rejected_predictions = np.where(accepted, prediction, "__unknown__")
    result = {
        "threshold": float(threshold),
        "known_samples": len(y),
        "known_acceptance_rate": float(accepted.mean()),
        "known_rejection_rate": float(1 - accepted.mean()),
        "coverage": float(accepted.mean()),
        "accepted_sample_accuracy": float(np.mean(prediction[accepted] == y[accepted]))
        if accepted.any()
        else None,
        "all_known_samples_correct_and_accepted": float(np.mean((prediction == y) & accepted)),
        "rejection_aware_macro_f1": float(
            prfs(y, rejected_predictions, labels=labels, average="macro", zero_division=0)[2]
        ),
        "confidence_quantiles": np.quantile(
            probabilities.max(1), [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1]
        ).tolist(),
    }
    if unknown_probabilities is not None and len(unknown_probabilities):
        rejected = unknown_probabilities.max(1) < threshold
        result.update(
            {
                "unknown_samples": len(rejected),
                "unknown_acceptance_rate": float(1 - rejected.mean()),
                "unknown_rejection_rate": float(rejected.mean()),
            }
        )
    else:
        result["unknown_performance"] = "UNVERIFIED: no suitable negatives"
    return result


def choose_threshold(probabilities, minimum_coverage, unknown_probabilities=None):
    grid = np.concatenate(([0.0], np.arange(0.30, 1.0, 0.01)))
    eligible = [float(t) for t in grid if np.mean(probabilities.max(1) >= t) >= minimum_coverage]
    if unknown_probabilities is None or not len(unknown_probabilities):
        return max(eligible)
    return max(eligible, key=lambda t: (np.mean(unknown_probabilities.max(1) < t), -t))
