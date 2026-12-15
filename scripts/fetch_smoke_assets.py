"""Retrieve only two reviewed, hash-pinned M1 smoke assets. No dataset acquisition."""

import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "reports/evidence/m1-assets.json"


def fetch() -> None:
    for entry in json.loads(MANIFEST.read_text(encoding="utf-8")):
        destination = ROOT / entry["path"]
        if destination.is_file():
            payload = destination.read_bytes()
        else:
            request = urllib.request.Request(entry["url"], headers={"User-Agent": "gesture-m1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = response.read(entry["size_bytes"] + 1)
        if len(payload) != entry["size_bytes"]:
            raise ValueError(f"Unexpected asset size: {entry['path']}")
        if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
            raise ValueError(f"Asset hash mismatch: {entry['path']}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            destination.write_bytes(payload)
        print(f"Verified {entry['path']}: {entry['sha256']}")


if __name__ == "__main__":
    fetch()
