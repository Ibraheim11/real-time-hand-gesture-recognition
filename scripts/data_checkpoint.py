"""Write an honest aggregate checkpoint without disclosing identifiers or media."""

import json
from datetime import UTC, datetime
from pathlib import Path


def checkpoint():
    root = Path("data/raw/hagrid-v2-1m")
    prefix = root / "annotations.zip.part"
    chunks = root / "download-chunks"
    http = root / "annotations.zip.http.json"
    info = {
        "checked_utc": datetime.now(UTC).isoformat(),
        "prefix_bytes": prefix.stat().st_size if prefix.exists() else 0,
        "completed_chunk_bytes": sum(p.stat().st_size for p in chunks.glob("*.chunk")),
        "partial_chunk_bytes": sum(p.stat().st_size for p in chunks.glob("*.tmp")),
        "http": json.loads(http.read_text()) if http.exists() else None,
        "complete_archive_present": (root / "annotations.zip").exists(),
        "validation_report_present": Path("reports/metrics/m2-validation.json").exists(),
        "original_sample_images": len(list(Path("data/samples/hagrid-parity").glob("*.jpg"))),
        "notebook": "created; execution must be established from actual cell outputs",
        "webcam": "NOT VERIFIED",
    }
    destination = Path("reports/metrics/m2-checkpoint.json")
    destination.write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    checkpoint()
