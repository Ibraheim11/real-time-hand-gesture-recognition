"""Export shared features only after the actual same-image diagnostic gate."""

import argparse
import json
from pathlib import Path

import numpy as np

from model.preprocess import FEATURE_NAMES, VERSION, features
from src.data.acquisition import sha256
from src.data.annotations import CLASSES, SPLITS
from src.data.pipeline import assert_isolation


def finalize(*, visual_review_recorded=False):
    metrics = Path("reports/metrics")
    report = json.loads((metrics / "m2-validation.json").read_text())
    parity = json.loads((metrics / "m2-compatibility.json").read_text())
    if parity["status"] != "PASS_DIAGNOSTIC_ONLY":
        raise ValueError("Same-image diagnostic has not passed; no ready artifacts exported")
    if report["feature_version"] != VERSION:
        raise ValueError("Feature contract changed")
    if any(report["retained"][f"{s}/{c}"]["selected"] == 0 for s in SPLITS for c in CLASSES):
        raise ValueError("A candidate class has no selected examples")
    root = Path("data/processed/hagrid-v2-1m")
    manifests = {s: json.loads((root / f"{s}-manifest.json").read_text()) for s in SPLITS}
    assert_isolation(manifests)
    for split in SPLITS:
        source_path = root / f"{split}-pending.npz"
        if sha256(source_path) != report["artifact_sha256"][source_path.name]:
            raise ValueError("Pending artifact changed")
        with np.load(source_path, allow_pickle=False) as source:
            # Fixed pre-approved implementation, no fitting or test feature selection.
            matrix = np.stack([features(points) for points in source["landmarks"]])
            labels = source["labels"].copy()
        destination = root / f"{split}-features.npz"
        np.savez_compressed(
            destination,
            features=matrix,
            labels=labels,
            version=np.array(VERSION),
            names=np.array(FEATURE_NAMES),
        )
        with np.load(destination, allow_pickle=False) as restored:
            np.testing.assert_array_equal(restored["features"], matrix)
        report["artifact_sha256"][destination.name] = sha256(destination)
    report["status"] = (
        "PASS_M2_M3_DATA_READY"
        if visual_review_recorded
        else "CONDITIONAL_SCIENTIFIC_REVIEW_REQUIRED"
    )
    if visual_review_recorded:
        report["scientific_review"] = {
            "visual_scope": "nine representative original-image indexed overlays, one per class",
            "findings": "gesture meanings and landmark index/full-image association supported",
            "limits": "bounded stratified diagnostic; no pixel-isotropic aspect correction "
            "or global quality guarantee; see measured detection counts",
            "original_detection_counts": parity["original_hand_counts"],
            "mirror_detection_counts": parity["mirror_runtime_diagnostic"]["hand_counts"],
            "publication": "actual trained-model release review still required",
        }
    report["coordinate_contract"] = (
        "full-image normalized xy; aspect correction omitted consistently"
    )
    report["compatibility_report_sha256"] = sha256(metrics / "m2-compatibility.json")
    # Automated diagnostics are evidence for review, not automatic semantic approval.
    (metrics / "m2-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["status"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--visual-review-recorded", action="store_true")
    finalize(visual_review_recorded=parser.parse_args().visual_review_recorded)
