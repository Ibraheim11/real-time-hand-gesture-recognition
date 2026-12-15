"""Bounded concurrent I/O for the same fixed validation diagnostic sample."""

import json
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from scripts.check_hagrid_compatibility import BASE, NEW, OLD
from src.data.acquisition import sha256
from src.data.annotations import CLASSES, records, validate_record
from src.data.pipeline import priority
from src.data.remote_zip import RangeReader


def prefetch():
    destination = Path("data/samples/hagrid-parity")
    destination.mkdir(parents=True, exist_ok=True)
    samples = {}
    with zipfile.ZipFile("data/raw/hagrid-v2-1m/annotations.zip") as archive:
        for label in CLASSES:
            member = next(n for n in archive.namelist() if n.endswith(f"/val/{label}.json"))
            with archive.open(member) as stream:
                eligible = [
                    (sid, row)
                    for sid, row in records(stream)
                    if validate_record(row, label)[0] is None
                ]
            samples[label] = sorted(eligible, key=lambda row: priority(row[0]))[:3]
    (destination / "annotation-plan.json").write_text(json.dumps(samples) + "\n")

    def fetch_class(label):
        url = BASE + (NEW if label in ("one", "rock") else OLD) + label + ".zip"
        reader = RangeReader(url, budget=32 * 1024**2, cache_dir="data/raw/http-ranges")
        rows = []
        with zipfile.ZipFile(reader) as archive:
            names = archive.namelist()
            for sid, _ in samples[label]:
                matches = [n for n in names if Path(n).name == sid + ".jpg"]
                if len(matches) != 1:
                    raise ValueError("Missing or ambiguous original image")
                member = archive.getinfo(matches[0])
                if member.file_size > 8 * 1024**2:
                    raise ValueError("Image exceeds diagnostic budget")
                path = destination / f"{sid}.jpg"
                if not path.exists():
                    payload = archive.read(member)
                    temporary = path.with_suffix(".tmp")
                    temporary.write_bytes(payload)
                    temporary.replace(path)
                if (
                    path.stat().st_size != member.file_size
                    or zlib.crc32(path.read_bytes()) != member.CRC
                ):
                    raise ValueError("Local image does not match source CRC")
                rows.append(
                    {
                        "sha256": sha256(path),
                        "bytes": path.stat().st_size,
                        "source": url,
                        "etag": reader.etag,
                    }
                )
        print(
            f"prefetched {label}: {len(rows)} images; {reader.transferred} network bytes",
            flush=True,
        )
        return label, rows

    manifest = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(fetch_class, label) for label in CLASSES]
        for future in as_completed(futures):
            label, rows = future.result()
            manifest[label] = rows
            (destination / "source-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    prefetch()
