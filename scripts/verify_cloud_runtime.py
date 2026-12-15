"""Verify real cloud-mode fixture inference without any final-test access."""

import os
from pathlib import Path

from model.inference import InferenceEngine, decode_image


def main():
    os.environ["GESTUREAI_CLOUD"] = "1"
    with InferenceEngine() as engine:
        assert engine.available
        result, _ = engine.process(decode_image(Path("data/samples/thumb_up.jpg").read_bytes()))
        assert result["state"] == "recognized" and result["label"] == "like"
        print(result)


if __name__ == "__main__":
    main()
