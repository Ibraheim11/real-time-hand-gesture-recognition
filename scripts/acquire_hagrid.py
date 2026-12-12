"""Acquire official annotations after the documented license review."""

import json

from src.data.acquisition import acquire

if __name__ == "__main__":
    print(json.dumps(acquire(), indent=2))
