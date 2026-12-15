"""Disk-backed validation, leakage quarantine and deterministic subject-capped sampling."""

import hashlib
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

from model.preprocess import FEATURE_NAMES, VERSION, features
from src.data.acquisition import sha256, validate_zip
from src.data.annotations import CLASSES, SPLITS, records, validate_record


def priority(sample_id):
    return hashlib.sha256(f"42:{sample_id}".encode()).hexdigest()


def assert_isolation(partitions):
    """Accept private manifests; fail on subjects, samples, or duplicate feature hashes."""
    for field in ("subject", "sample", "raw_hash", "feature_hash"):
        seen = set()
        for split in SPLITS:
            values = {row[field] for row in partitions[split]}
            if field != "subject" and len(values) != len(partitions[split]):
                raise ValueError(f"Within-partition duplicate: {field}")
            if seen & values:
                raise ValueError(f"Cross-partition overlap: {field}")
            seen.update(values)


def run(config_path=Path("configs/data-pipeline.json")):
    config = json.loads(config_path.read_text())
    if tuple(config["classes"]) != CLASSES or config["seed"] != 42:
        raise ValueError("Unexpected taxonomy/seed")
    if config["feature_version"] != VERSION:
        raise ValueError("Feature contract mismatch")
    root = Path("data/processed/hagrid-v2-1m")
    root.mkdir(parents=True, exist_ok=True)
    archive_path = Path("data/raw/hagrid-v2-1m/annotations.zip")
    provenance = json.loads(Path("reports/metrics/m2-acquisition.json").read_text())
    if sha256(archive_path) != provenance["sha256"]:
        raise ValueError("Archive changed since acquisition")
    db_path = root / "inspection.sqlite"
    db = sqlite3.connect(db_path)
    db.execute("PRAGMA cache_size=-16384")
    db.execute("PRAGMA temp_store=FILE")
    db.execute("CREATE TABLE IF NOT EXISTS identities (sample TEXT, subject TEXT, split TEXT)")
    db.execute(
        "CREATE TABLE IF NOT EXISTS hands (sample TEXT, subject TEXT, split TEXT, label TEXT, "
        "raw_hash TEXT, feature_hash TEXT, priority TEXT, points BLOB)"
    )
    db.execute("CREATE TABLE IF NOT EXISTS progress (member TEXT PRIMARY KEY, stats TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS contract (value TEXT)")
    contract = json.dumps({"archive": provenance["sha256"], "config": config}, sort_keys=True)
    stored = db.execute("SELECT value FROM contract").fetchone()
    if stored is not None and stored[0] != contract:
        raise ValueError("Audit belongs to a different archive/config; preserve separately")
    if stored is None:
        db.execute("INSERT INTO contract VALUES (?)", (contract,))
    db.commit()
    counts, exclusions, schema = Counter(), Counter(), Counter()
    for (stats,) in db.execute("SELECT stats FROM progress"):
        stats = json.loads(stats)
        counts.update(stats["counts"])
        exclusions.update(stats["exclusions"])
        schema.update(stats["schema"])
    with zipfile.ZipFile(archive_path) as archive:
        validate_zip(archive)
        for split in SPLITS:
            for label in CLASSES:
                member_key = f"{split}/{label}"
                if db.execute("SELECT 1 FROM progress WHERE member=?", (member_key,)).fetchone():
                    continue
                member_counts, member_exclusions, member_schema = Counter(), Counter(), Counter()
                matches = [n for n in archive.namelist() if n.endswith(f"/{split}/{label}.json")]
                if len(matches) != 1:
                    raise ValueError(f"Missing/ambiguous member: {split}/{label}")
                with archive.open(matches[0]) as source:
                    for sample, record in records(source):
                        member_counts[member_key] += 1
                        if isinstance(record, dict):
                            member_schema.update(record.keys())
                            subject = record.get("user_id")
                            if isinstance(subject, str) and subject:
                                db.execute(
                                    "INSERT INTO identities VALUES (?,?,?)",
                                    (sample, subject, split),
                                )
                        reason, points = validate_record(record, label)
                        if reason:
                            member_exclusions[f"{split}/{label}/{reason}"] += 1
                            continue
                        raw = np.asarray(points, dtype="<f8").tobytes()
                        normalized = features(points).astype("<f4").tobytes()
                        db.execute(
                            "INSERT INTO hands VALUES (?,?,?,?,?,?,?,?)",
                            (
                                sample,
                                record["user_id"],
                                split,
                                label,
                                hashlib.sha256(raw).hexdigest(),
                                hashlib.sha256(normalized).hexdigest(),
                                priority(sample),
                                raw,
                            ),
                        )
                db.execute(
                    "INSERT INTO progress VALUES (?,?)",
                    (
                        member_key,
                        json.dumps(
                            {
                                "counts": dict(member_counts),
                                "exclusions": dict(member_exclusions),
                                "schema": dict(member_schema),
                            }
                        ),
                    ),
                )
                db.commit()  # Member rows and its completion marker are committed together.
                counts.update(member_counts)
                exclusions.update(member_exclusions)
                schema.update(member_schema)
                print(f"validated {split}/{label}: {counts[f'{split}/{label}']}", flush=True)
    for table, field in (("identities", "subject"), ("identities", "sample")):
        db.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_{field} ON {table}({field},split)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_hands_order ON hands(split,label,priority)")
    overlap = {}
    for field in ("subject", "sample"):
        condition = "COUNT(DISTINCT split)>1" if field == "subject" else "COUNT(*)>1"
        db.execute(
            f"CREATE TABLE IF NOT EXISTS bad_{field} AS SELECT {field} FROM identities "
            f"GROUP BY {field} HAVING {condition}"
        )
        overlap[field] = db.execute(f"SELECT COUNT(*) FROM bad_{field}").fetchone()[0]
    for field in ("raw_hash", "feature_hash"):
        db.execute(f"CREATE INDEX IF NOT EXISTS idx_{field} ON hands({field})")
        db.execute(
            f"CREATE TABLE IF NOT EXISTS bad_{field} AS SELECT {field} FROM hands "
            f"GROUP BY {field} HAVING COUNT(*)>1"
        )
        overlap[field] = db.execute(f"SELECT COUNT(*) FROM bad_{field}").fetchone()[0]
    for field in ("subject", "sample", "raw_hash", "feature_hash"):
        db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS idx_bad_{field} ON bad_{field}({field})")
    quarantine = {}
    preceding = ""
    for field in ("subject", "sample", "raw_hash", "feature_hash"):
        rows = db.execute(
            "SELECT split,label,COUNT(*) FROM hands h WHERE "
            f"EXISTS (SELECT 1 FROM bad_{field} b WHERE b.{field}=h.{field}) "
            + preceding
            + " GROUP BY split,label"
        )
        for split, label, number in rows:
            quarantine[f"{split}/{label}/{field}"] = number
        preceding += f" AND NOT EXISTS (SELECT 1 FROM bad_{field} b WHERE b.{field}=h.{field})"
    selected, selected_points, retained = {}, {}, {}
    for split in SPLITS:
        selected[split], selected_points[split] = [], []
        for label in CLASSES:
            subjects = Counter()
            query = (
                "SELECT sample,subject,raw_hash,feature_hash,points FROM hands h "
                "WHERE split=? AND label=? "
                + " ".join(
                    f"AND NOT EXISTS (SELECT 1 FROM bad_{f} b WHERE b.{f}=h.{f})"
                    for f in ("subject", "sample", "raw_hash", "feature_hash")
                )
                + " ORDER BY priority,sample"
            )
            available = 0
            kept = 0
            for sample, subject, raw_hash, feature_hash, blob in db.execute(query, (split, label)):
                available += 1
                if kept >= config["per_class"][split]:
                    continue
                if subjects[subject] >= config["max_per_subject_per_class_split"]:
                    continue
                subjects[subject] += 1
                kept += 1
                selected[split].append(
                    dict(
                        sample=sample,
                        subject=subject,
                        label=label,
                        raw_hash=raw_hash,
                        feature_hash=feature_hash,
                    )
                )
                selected_points[split].append(np.frombuffer(blob, dtype="<f8").reshape(21, 2))
            retained[f"{split}/{label}"] = {
                "eligible": available,
                "selected": kept,
                "subjects": len(subjects),
                "valid_before_quarantine": db.execute(
                    "SELECT COUNT(*) FROM hands WHERE split=? AND label=?", (split, label)
                ).fetchone()[0],
                "valid_subjects_before_quarantine": db.execute(
                    "SELECT COUNT(DISTINCT subject) FROM hands WHERE split=? AND label=?",
                    (split, label),
                ).fetchone()[0],
            }
    assert_isolation(selected)
    artifact_hashes = {}
    for split in SPLITS:
        if not selected[split]:
            raise ValueError(f"No valid samples in {split}")
        path = root / f"{split}-pending.npz"
        np.savez_compressed(
            path,
            landmarks=np.stack(selected_points[split]),
            labels=np.array([r["label"] for r in selected[split]]),
        )
        with np.load(path, allow_pickle=False) as restored:
            np.testing.assert_array_equal(restored["landmarks"], selected_points[split])
        artifact_hashes[path.name] = sha256(path)
        (root / f"{split}-manifest.json").write_text(json.dumps(selected[split], indent=2) + "\n")
    db.commit()
    db.close()
    report = {
        "status": "BLOCKED_PENDING_SAME_IMAGE_COMPATIBILITY",
        "dataset": config["dataset"],
        "archive_sha256": provenance["sha256"],
        "seed": 42,
        "feature_version": VERSION,
        "feature_dimensionality": len(FEATURE_NAMES),
        "raw_records": dict(counts),
        "raw_total": sum(counts.values()),
        "validation_passed_total": sum(counts.values()) - sum(exclusions.values()),
        "exclusions": dict(exclusions),
        "quarantine_exclusions_disjoint": quarantine,
        "schema_field_counts": dict(schema),
        "overlap_groups_quarantined": overlap,
        "retained": retained,
        "selected_total": sum(map(len, selected.values())),
        "split_sizes": {s: len(rows) for s, rows in selected.items()},
        "selected_cross_split_overlap": {
            f: 0 for f in ("subject", "sample", "raw_hash", "feature_hash")
        },
        "artifact_sha256": artifact_hashes,
        "coordinate_contract": "full-image vs cropped and image aspect ratio not yet verified",
        "test_access": "integrity/filtering/aggregate counts only; no feature selection or tuning",
    }
    Path("reports/metrics/m2-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
