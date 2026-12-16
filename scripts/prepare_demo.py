"""Stage only the reviewed pretrained demo and example in the component folder."""

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

from model.cloud_demo import SHA256, SIZE, URL

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "src/ui/browser_gesture"


def stage(name, url, size, digest):
    path = COMPONENT / name
    if path.exists():
        payload = path.read_bytes()
    else:
        with urlopen(url, timeout=60) as response:
            payload = response.read(size + 1)
    if len(payload) != size or hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError(f"Invalid demo asset: {name}")
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(payload)


if __name__ == "__main__":
    entries = json.loads((ROOT / "reports/evidence/m1-assets.json").read_text())
    photo = next(entry for entry in entries if entry["path"] == "data/samples/thumb_up.jpg")
    stage("thumb_up.jpg", photo["url"], photo["size_bytes"], photo["sha256"])
    stage("gesture_recognizer.task", URL, SIZE, SHA256)
