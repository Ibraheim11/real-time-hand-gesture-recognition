"""Exercise full disk-backed validation using a tiny synthetic archive."""

import json
import zipfile
from pathlib import Path

import numpy as np

from model.preprocess import VERSION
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
