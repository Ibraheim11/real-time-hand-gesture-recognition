"""Inspect only a bounded official validation annotation member before bulk processing."""

import json
import zipfile
from pathlib import Path

from src.data.acquisition import ANNOTATIONS_URL
from src.data.annotations import records
from src.data.remote_zip import RangeReader

if __name__ == "__main__":
    with zipfile.ZipFile(RangeReader(ANNOTATIONS_URL, budget=8 * 1024**2)) as archive:
        names = [n for n in archive.namelist() if n.endswith("/val/like.json")]
        if len(names) != 1:
            raise ValueError("Expected one validation like member")
        with archive.open(names[0]) as source:
            sample_id, annotation = next(records(source))
        destination = Path("data/raw/hagrid-v2-1m/schema-example.json")
        destination.write_text(json.dumps({sample_id: annotation}, indent=2))
        print(json.dumps({"member": names[0], "annotation": annotation}, indent=2))
