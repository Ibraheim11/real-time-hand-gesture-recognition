"""Exercise full disk-backed validation using a tiny synthetic archive."""

import json
import zipfile
from pathlib import Path

import numpy as np
import pytest

from model.preprocess import VERSION
from scripts.finalize_data import finalize
from src.data.acquisition import sha256
from src.data.annotations import CLASSES, SPLITS
from src.data.pipeline import run


def test_artifacts_resume_reproducibility_and_quarantine(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    archive_path = Path("data/raw/hagrid-v2-1m/annotations.zip")
    archive_path.parent.mkdir(parents=True)
    Path("reports/metrics").mkdir(parents=True)
    Path("configs").mkdir()
    rng = np.random.default_rng(42)
    with zipfile.ZipFile(archive_path, "w") as archive:
        for split in SPLITS:
            for label in CLASSES:
                rows = {}
                for i in range(4):
                    rows[f"{split}-{label}-{i}"] = {
                        "user_id": "overlapping-subject" if i == 0 else f"{split}-{label}-{i}",
                        "labels": [label],
                        "bboxes": [[0, 0, 1, 1]],
                        "hand_landmarks": [rng.uniform(0.1, 0.9, (21, 2)).tolist()],
                    }
                rows[f"{split}-{label}-missing"] = {"user_id": "missing"}
                archive.writestr(f"annotations/{split}/{label}.json", json.dumps(rows))
    Path("reports/metrics/m2-acquisition.json").write_text(
        json.dumps({"sha256": sha256(archive_path)})
    )
    Path("configs/data-pipeline.json").write_text(
        json.dumps(
            {
                "classes": CLASSES,
                "seed": 42,
                "feature_version": VERSION,
                "dataset": "synthetic test only",
                "per_class": {s: 2 for s in SPLITS},
                "max_per_subject_per_class_split": 1,
            }
        )
    )
    first = run()
    second = run()
    assert first == second
    # Even invalid records contribute identities to the conservative subject audit.
    assert first["overlap_groups_quarantined"]["subject"] == 2
    assert first["split_sizes"] == {s: 18 for s in SPLITS}
    assert sum(first["exclusions"].values()) == 27
    assert sum(first["quarantine_exclusions_disjoint"].values()) == 27
    for split in SPLITS:
        path = Path(f"data/processed/hagrid-v2-1m/{split}-pending.npz")
        with np.load(path, allow_pickle=False) as restored:
            assert restored["landmarks"].shape == (18, 21, 2)
            assert set(restored["labels"]) == set(CLASSES)
    Path("reports/metrics/m2-compatibility.json").write_text(json.dumps({"status": "BLOCKED"}))
    with pytest.raises(ValueError, match="diagnostic has not passed"):
        finalize()
    assert not Path("data/processed/hagrid-v2-1m/train-features.npz").exists()
    Path("reports/metrics/m2-compatibility.json").write_text(
        json.dumps({"status": "PASS_DIAGNOSTIC_ONLY", "purpose": "synthetic test only"})
    )
    finalize()
    with np.load("data/processed/hagrid-v2-1m/train-features.npz", allow_pickle=False) as artifact:
        assert artifact["features"].shape == (18, 52)
        assert artifact["version"].item() == VERSION
        assert len(artifact["names"]) == 52
    report = json.loads(Path("reports/metrics/m2-validation.json").read_text())
    assert report["status"] == "CONDITIONAL_SCIENTIFIC_REVIEW_REQUIRED"
