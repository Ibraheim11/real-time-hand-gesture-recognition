"""Validate and sample official partitions without model training."""

import json

from src.data.pipeline import run

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
