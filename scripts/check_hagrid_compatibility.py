"""Same-image validation-only comparison; original media and rows stay ignored."""

import hashlib
import io
import json
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import mediapipe as mp
import numpy as np
from PIL import Image

from model.hand_detector import create_smoke_detector
from model.preprocess import features
from scripts.fetch_smoke_assets import ROOT, fetch
from src.data.acquisition import ANNOTATIONS_URL, sha256
from src.data.annotations import CLASSES, records, validate_record
from src.data.pipeline import priority
from src.data.remote_zip import RangeReader

BASE = "https://rndml-team-cv.obs.ru-moscow-1.hc.sbercloud.ru/datasets/"
OLD = "hagrid/hagrid_dataset_new_554800/hagrid_dataset/"
NEW = "hagrid_v2/hagrid_v2_zip/"
# Fixed diagnostic thresholds, not model performance or hyperparameter tuning.
CRITERIA = {
    "samples_per_class": 3,
    "one_hand_rate_min": 0.9,
    "median_point_error_max": 0.10,
    "p95_point_error_max": 0.25,
    "median_feature_rmse_max": 0.10,
    "p95_feature_rmse_max": 0.25,
}


def run():
    fetch()
    destination = Path("data/samples/hagrid-parity")
    destination.mkdir(parents=True, exist_ok=True)
    local = Path("data/raw/hagrid-v2-1m/annotations.zip")
    source = (
        local
        if local.exists()
        else RangeReader(ANNOTATIONS_URL, budget=40 * 1024**2, cache_dir="data/raw/http-ranges")
    )
    samples = {}
    with zipfile.ZipFile(source) as archive:
        for label in CLASSES:
            member = next(n for n in archive.namelist() if n.endswith(f"/val/{label}.json"))
            eligible = []
            with archive.open(member) as stream:
                for sample_id, record in records(stream):
                    reason, _ = validate_record(record, label)
                    if reason is None:
                        eligible.append((sample_id, record))
            samples[label] = sorted(eligible, key=lambda row: priority(row[0]))[:3]
            print(f"selected validation diagnostic records for {label}", flush=True)
    (destination / "annotation-plan.json").write_text(json.dumps(samples) + "\n")
    results, errors = [], []
    with create_smoke_detector(ROOT / "assets/hand_landmarker.task") as detector:
        for label, rows in samples.items():
            url = BASE + (NEW if label in ("one", "rock") else OLD) + label + ".zip"
            try:
                reader = RangeReader(url, budget=32 * 1024**2, cache_dir="data/raw/http-ranges")
                with zipfile.ZipFile(reader) as archive:
                    lookup = {}
                    for name in archive.namelist():
                        if name.lower().endswith(".jpg"):
                            sample = Path(name).stem
                            if sample in lookup:
                                raise ValueError("Ambiguous original image identifier")
                            lookup[sample] = name
                    for sample_id, record in rows:
                        path = destination / f"{sample_id}.jpg"
                        member = archive.getinfo(lookup[sample_id])
                        if member.file_size > 8 * 1024**2:
                            raise ValueError("Image exceeds sample budget")
                        if not path.exists():
                            path.write_bytes(archive.read(member))  # ZIP CRC verified by read.
                        if (
                            path.stat().st_size != member.file_size
                            or zlib.crc32(path.read_bytes()) != member.CRC
                        ):
                            raise ValueError("Stored diagnostic image does not match source CRC")
                        with Image.open(io.BytesIO(path.read_bytes())) as image:
                            rgb = np.asarray(image.convert("RGB"))
                            exif_orientation = image.getexif().get(274, 1)
                        detection = detector.detect(
                            mp.Image(
                                image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)
                            )
                        )
                        result = {
                            "label": label,
                            "image_sha256": sha256(path),
                            "image_bytes": path.stat().st_size,
                            "archive_url": url,
                            "archive_etag": reader.etag,
                            "size_wh": [rgb.shape[1], rgb.shape[0]],
                            "hands": len(detection.hand_landmarks),
                            "exif_orientation": exif_orientation,
                        }
                        if result["hands"] == 1:
                            stored = np.asarray(record["hand_landmarks"][0])
                            actual = np.array([[p.x, p.y] for p in detection.hand_landmarks[0]])
                            radius = np.linalg.norm(stored - stored[0], axis=1).max()
                            result["point_error"] = float(
                                np.linalg.norm(actual - stored, axis=1).mean() / radius
                            )
                            result["feature_rmse"] = float(
                                np.sqrt(np.mean((features(actual) - features(stored)) ** 2))
                            )
                            result["handedness"] = detection.handedness[0][0].category_name
                            reflected = detector.detect(
                                mp.Image(
                                    image_format=mp.ImageFormat.SRGB,
                                    data=np.ascontiguousarray(rgb[:, ::-1]),
                                )
                            )
                            result["mirror_hands"] = len(reflected.hand_landmarks)
                            if len(reflected.hand_landmarks) == 1:
                                reflected_points = [[p.x, p.y] for p in reflected.hand_landmarks[0]]
                                expected = features(actual).copy()
                                expected[:42:2] *= -1
                                result["mirror_feature_rmse"] = float(
                                    np.sqrt(np.mean((features(reflected_points) - expected) ** 2))
                                )
                                result["mirror_handedness"] = reflected.handedness[0][
                                    0
                                ].category_name
                            # Alternative coordinate hypotheses, for diagnostic comparison only.
                            box = np.asarray(record["bboxes"][0])
                            crop_mapped = stored * box[2:] + box[:2]
                            mirrored = stored.copy()
                            mirrored[:, 0] = 1 - mirrored[:, 0]
                            result["crop_mapped_error"] = float(
                                np.linalg.norm(actual - crop_mapped, axis=1).mean() / radius
                            )
                            result["mirrored_error"] = float(
                                np.linalg.norm(actual - mirrored, axis=1).mean() / radius
                            )
                            # Private visual diagnostic contains original personal media.
                            fig, ax = plt.subplots(figsize=(5, 5))
                            ax.imshow(rgb)
                            ax.scatter(
                                stored[:, 0] * rgb.shape[1],
                                stored[:, 1] * rgb.shape[0],
                                s=8,
                                label="annotation",
                            )
                            ax.scatter(
                                actual[:, 0] * rgb.shape[1],
                                actual[:, 1] * rgb.shape[0],
                                s=8,
                                label="runtime",
                            )
                            ax.legend()
                            for index in (0, 4, 8, 12, 16, 20):
                                ax.text(
                                    actual[index, 0] * rgb.shape[1],
                                    actual[index, 1] * rgb.shape[0],
                                    str(index),
                                    fontsize=8,
                                )
                            ax.set_xlim(
                                (box[0] - 0.05) * rgb.shape[1],
                                (box[0] + box[2] + 0.05) * rgb.shape[1],
                            )
                            ax.set_ylim(
                                (box[1] + box[3] + 0.05) * rgb.shape[0],
                                (box[1] - 0.05) * rgb.shape[0],
                            )
                            fig.savefig(destination / f"{sample_id}-private.png")
                            plt.close(fig)
                        results.append(result)
                print(f"parity {label}: transferred {reader.transferred} bytes", flush=True)
            except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
                errors.append(
                    {
                        "label": label,
                        "error": "Original-image retrieval or validation failed",
                        "type": type(error).__name__,
                    }
                )
                print(f"parity blocked {label}: {error}", flush=True)
    good = [row for row in results if "point_error" in row]
    counts = Counter(row["label"] for row in good)
    summary = {
        "status": "BLOCKED",
        "criteria": CRITERIA,
        "attempted": len(results),
        "one_hand": len(good),
        "one_hand_per_class": dict(counts),
        "errors": errors,
        "source": "official original class ZIP HTTP ranges, validation only",
        "mirroring_policy": "original unmirrored inputs; signed x retained",
        "coordinate_policy": "normalized x/image_width, y/image_height; no aspect correction",
        "physical_webcam": "NOT VERIFIED",
        "handedness_counts": dict(Counter(r.get("handedness", "missing") for r in results)),
        "original_hand_counts": dict(Counter(r["hands"] for r in results)),
        "image_size_counts": dict(Counter(str(r["size_wh"]) for r in results)),
        "nontrivial_exif_orientation": sum(r.get("exif_orientation", 1) != 1 for r in results),
    }
    if good:
        for metric in ("point_error", "feature_rmse", "crop_mapped_error", "mirrored_error"):
            values = [r[metric] for r in good]
            summary[metric] = {
                "median": float(np.median(values)),
                "p95": float(np.percentile(values, 95)),
            }
        passed = (
            len(results) == len(CLASSES) * 3
            and not errors
            and len(good) / len(results) >= CRITERIA["one_hand_rate_min"]
            and all(counts[c] >= 2 for c in CLASSES)
            and summary["point_error"]["median"] <= CRITERIA["median_point_error_max"]
            and summary["point_error"]["p95"] <= CRITERIA["p95_point_error_max"]
            and summary["feature_rmse"]["median"] <= CRITERIA["median_feature_rmse_max"]
            and summary["feature_rmse"]["p95"] <= CRITERIA["p95_feature_rmse_max"]
        )
        summary["status"] = "PASS_DIAGNOSTIC_ONLY" if passed else "FAIL_OR_INSUFFICIENT"
        if summary["nontrivial_exif_orientation"]:
            summary["status"] = "BLOCKED_EXIF_ORIENTATION_REVIEW"
        mirror_errors = [r["mirror_feature_rmse"] for r in good if "mirror_feature_rmse" in r]
        if mirror_errors:
            summary["mirror_runtime_diagnostic"] = {
                "attempted": len(good),
                "one_hand": len(mirror_errors),
                "hand_counts": dict(Counter(r["mirror_hands"] for r in good)),
                "median_feature_rmse": float(np.median(mirror_errors)),
                "p95_feature_rmse": float(np.percentile(mirror_errors, 95)),
            }
    # Local manifest contains only hashes/diagnostic values; still kept with private samples.
    (destination / "comparison.json").write_text(json.dumps(results, indent=2) + "\n")
    summary["private_manifest_sha256"] = hashlib.sha256(
        (destination / "comparison.json").read_bytes()
    ).hexdigest()
    Path("reports/metrics/m2-compatibility.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        report = {
            "status": "BLOCKED",
            "criteria": CRITERIA,
            "phase": "source annotation acquisition or schema inspection",
            "error_type": type(error).__name__,
            "error": str(error),
            "physical_webcam": "NOT VERIFIED",
        }
        Path("reports/metrics/m2-compatibility.json").write_text(
            json.dumps(report, indent=2) + "\n"
        )
        raise
