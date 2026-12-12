"""Bounded, resumable official acquisition; payloads are always private."""

import hashlib
import json
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

ANNOTATIONS_URL = (
    "https://rndml-team-cv.obs.ru-moscow-1.hc.sbercloud.ru/"
    "datasets/hagrid_v2/annotations_with_landmarks/annotations.zip"
)
LICENSE_URL = "https://raw.githubusercontent.com/hukenovs/hagrid/master/license/en_us.pdf"
LICENSE_SHA256 = "14f4845e9c8d3de875cbac4139491da368ab1040a7f565e02894477279134d22"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_ranges(url, partial, size, etag):
    """Six bounded I/O connections; persist chunks and reuse a sequential prefix."""
    chunk_size = 8 * 1024**2
    prefix = partial.stat().st_size if partial.exists() else 0
    if prefix > size:
        raise ValueError("Partial exceeds source size")
    chunks = partial.parent / "download-chunks"
    chunks.mkdir(exist_ok=True)

    def fetch(start):
        end = min(start + chunk_size, size) - 1
        path = chunks / f"{start:012d}.chunk"
        if path.exists() and path.stat().st_size == end - start + 1:
            return
        temporary = path.with_suffix(".tmp")
        for attempt in range(5):
            try:
                have = temporary.stat().st_size if temporary.exists() else 0
                if have == end - start + 1:
                    temporary.replace(path)
                    return
                if have > end - start + 1:
                    raise ValueError("Existing range exceeds its declared length")
                resume = start + have
                request = urllib.request.Request(
                    url,
                    headers={
                        "Range": f"bytes={resume}-{end}",
                        "If-Range": etag,
                    },
                )
                with urllib.request.urlopen(request, timeout=90) as response:
                    if (
                        response.status != 206
                        or response.headers.get("ETag") != etag
                        or response.headers.get("Content-Range") != f"bytes {resume}-{end}/{size}"
                    ):
                        raise ValueError("Chunk source/range mismatch")
                    remaining = end - resume + 1
                    with temporary.open("ab") as target:
                        while remaining:
                            payload = response.read(min(1024**2, remaining))
                            if not payload:
                                raise OSError("Truncated range")
                            target.write(payload)
                            remaining -= len(payload)
                    temporary.replace(path)
                return
            except (OSError, TimeoutError):
                if attempt == 4:
                    raise
                time.sleep(2**attempt)

    starts = list(range(prefix // chunk_size * chunk_size, size, chunk_size))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(fetch, starts))
    with partial.open("ab") as target:
        for start in starts:
            with (chunks / f"{start:012d}.chunk").open("rb") as source:
                source.seek(max(0, prefix - start))
                while payload := source.read(1024**2):
                    target.write(payload)
                    prefix += len(payload)


def download(url: str, destination: Path, max_bytes: int) -> dict:
    """Resume only against the same ETag, validating range and final size."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
        size, etag = int(r.headers["Content-Length"]), r.headers.get("ETag")
    if size > max_bytes or not etag:
        raise ValueError("Download exceeds budget or lacks a resume validator")
    partial = destination.with_suffix(destination.suffix + ".part")
    metadata = destination.with_suffix(destination.suffix + ".http.json")
    expected = {"url": url, "bytes": size, "etag": etag}
    previous = json.loads(metadata.read_text()) if metadata.exists() else None
    if destination.exists():
        if previous != expected or destination.stat().st_size != size:
            raise ValueError("Existing destination is not validated; preserve and inspect it")
    else:
        has_chunks = size > 100_000_000 and (partial.parent / "download-chunks").exists()
        if (partial.exists() or has_chunks) and previous != expected:
            raise ValueError("Partial source changed; preserve and inspect it")
        metadata.write_text(json.dumps(expected, indent=2) + "\n")
        if size > 100_000_000:
            download_ranges(url, partial, size, etag)
        for attempt in range(5):
            offset = partial.stat().st_size if partial.exists() else 0
            if offset == size:
                break
            if offset > size:
                raise ValueError("Partial larger than source")
            headers = {"Range": f"bytes={offset}-", "If-Range": etag} if offset else {}
            try:
                request = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(request, timeout=90) as response:
                    if offset and (
                        response.status != 206
                        or response.headers.get("Content-Range")
                        != f"bytes {offset}-{size - 1}/{size}"
                    ):
                        raise ValueError("Server did not honor the resume range")
                    if response.headers.get("ETag") != etag:
                        raise ValueError("Source changed during download")
                    with partial.open("ab" if offset else "wb") as target:
                        while chunk := response.read(1024 * 1024):
                            offset += len(chunk)
                            if offset > size:
                                raise ValueError("Response exceeded declared size")
                            target.write(chunk)
                if offset == size:
                    break
            except (OSError, TimeoutError):
                if attempt == 4:
                    raise
                time.sleep(2**attempt)
        if not partial.exists() or partial.stat().st_size != size:
            raise ValueError("Incomplete download")
        partial.replace(destination)
    return {**expected, "sha256": sha256(destination)}


def validate_zip(archive: zipfile.ZipFile) -> None:
    """No extraction is needed. Reject unsafe names and decompression budgets."""
    names = set()
    total = 0
    for member in archive.infolist():
        path = PurePosixPath(member.filename)
        if (
            member.orig_filename != member.filename
            or path.is_absolute()
            or ".." in path.parts
            or "\\" in member.filename
            or ":" in member.filename
            or member.filename in names
            or (member.external_attr >> 16) & 0o170000 == 0o120000
        ):
            raise ValueError("Unsafe or duplicate ZIP member")
        names.add(member.filename)
        total += member.file_size
        if member.file_size > 512 * 1024**2 or total > 5 * 1024**3:
            raise ValueError("ZIP exceeds uncompressed budget")


def acquire() -> dict:
    root = Path("data/raw/hagrid-v2-1m")
    license_info = download(LICENSE_URL, root / "license.pdf", 200_000)
    if license_info["sha256"] != LICENSE_SHA256:
        raise ValueError("License changed: review before acquiring data")
    info = download(ANNOTATIONS_URL, root / "annotations.zip", 750_000_000)
    with zipfile.ZipFile(root / "annotations.zip") as archive:
        validate_zip(archive)
        bad = archive.testzip()
        if bad:
            raise ValueError(f"CRC failed: {bad}")
        info["members"] = len(archive.infolist())
        info["uncompressed_bytes"] = sum(m.file_size for m in archive.infolist())
    info.update(
        {
            "license": license_info,
            "crc": "all members passed",
            "checked_utc": datetime.now(UTC).isoformat(),
            "dataset_version": "HaGRIDv2-1M (2024-09-24)",
            "upstream_revision": "1f2ff7b2a6e648ad50328e565428bb1130cced01",
        }
    )
    Path("reports/metrics/m2-acquisition.json").write_text(json.dumps(info, indent=2) + "\n")
    return info
