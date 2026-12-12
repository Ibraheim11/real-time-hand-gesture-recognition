"""Small private out-of-taxonomy annotation sets from the already acquired archive."""

import hashlib
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

from model.preprocess import features
from src.data.acquisition import sha256
from src.data.annotations import records, validate_record
from src.data.pipeline import priority
from src.training.experiments import digest_object, read_json, save_json

ROOT = Path("data/processed/m4-m5-negatives")


def negatives(split, config, known_manifests, *, frozen=None):
    if split not in ("val", "test"):
        raise ValueError("Negatives are validation or evaluation only")
    if split == "test" and (not frozen or not frozen.get("selection_frozen")):
        raise PermissionError("Evaluation negatives are inaccessible before freeze")
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / f"{split}.npz"
    metadata_path = ROOT / f"{split}-metadata.json"
    manifest_path = ROOT / f"{split}-manifest.json"
    contract = digest_object({"config": config, "known": known_manifests})
    if metadata_path.exists():
        metadata = read_json(metadata_path)
        if metadata["contract"] != contract or sha256(path) != metadata["sha256"]:
            raise ValueError("Existing negative fixture contract/integrity changed")
        with np.load(path, allow_pickle=False) as source:
            return source["features"].copy(), metadata
    denied = {
        f: {r[f] for rows in known_manifests.values() for r in rows}
        for f in ("subject", "sample", "raw_hash", "feature_hash")
    }
    if split == "test":
        validation_manifest = ROOT / "val-manifest.json"
        if validation_manifest.exists():
            for row in read_json(validation_manifest):
                for field in denied:
                    denied[field].add(row[field])
    rows, matrices, exclusions, counts = [], [], Counter(), Counter()
    with zipfile.ZipFile("data/raw/hagrid-v2-1m/annotations.zip") as archive:
        for label in config["unknown_labels"]:
            matches = [n for n in archive.namelist() if n.endswith(f"/{split}/{label}.json")]
            if len(matches) != 1:
                exclusions["missing_member/" + label] += 1
                continue
            candidates = []
            with archive.open(matches[0]) as source:
                for sid, record in records(source):
                    counts[label + "/raw"] += 1
                    reason, points = validate_record(
                        record, label, allowed_labels=config["unknown_labels"]
                    )
                    if reason:
                        exclusions[reason] += 1
                        continue
                    raw_hash = hashlib.sha256(np.asarray(points, dtype="<f8").tobytes()).hexdigest()
                    vector = features(points)
                    feature_hash = hashlib.sha256(vector.astype("<f4").tobytes()).hexdigest()
                    identity = dict(
                        sample=sid,
                        subject=record["user_id"],
                        raw_hash=raw_hash,
                        feature_hash=feature_hash,
                        label=label,
                    )
                    if any(identity[f] in denied[f] for f in denied):
                        exclusions["known_or_prior_partition_identity_overlap"] += 1
                        continue
                    candidates.append((sid, identity, vector))
            subjects = Counter()
            kept = 0
            for _, identity, vector in sorted(candidates, key=lambda r: priority(r[0])):
                if kept >= config["negative_per_class_per_partition"]:
                    break
                if subjects[identity["subject"]] >= config["negative_subject_cap"]:
                    continue
                if any(identity[f] in denied[f] for f in ("sample", "raw_hash", "feature_hash")):
                    continue
                subjects[identity["subject"]] += 1
                rows.append(identity)
                matrices.append(vector)
                kept += 1
                for field in ("sample", "raw_hash", "feature_hash"):
                    denied[field].add(identity[field])
            counts[label + "/selected"] = kept
    matrix = np.stack(matrices) if matrices else np.empty((0, 52), dtype=np.float32)
    np.savez_compressed(path, features=matrix)
    save_json(manifest_path, rows)
    metadata = {
        "contract": contract,
        "partition": split,
        "sha256": sha256(path),
        "selected": len(rows),
        "subjects": len({r["subject"] for r in rows}),
        "counts": dict(counts),
        "exclusions": dict(exclusions),
        "known_selected_identity_overlap": 0,
        "validation_negative_overlap": 0 if split == "test" else None,
        "limitation": "annotation-only negatives; source/runtime diagnostic was on known classes",
    }
    save_json(metadata_path, metadata)
    save_json(Path(f"reports/metrics/m5-negatives-{split}.json"), metadata)
    return matrix, metadata
