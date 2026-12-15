"""Real pretrained demo acceptance using licensed fixture, never final-test rows."""

import json
from pathlib import Path

import numpy as np

from model.cloud_demo import DemoEngine
from model.inference import decode_image


def main():
    with DemoEngine() as engine:
        assert engine.available, engine.error
        result, annotated = engine.process(
            decode_image(Path("data/samples/thumb_up.jpg").read_bytes())
        )
        assert result["state"] == "recognized" and result["label"] == "Thumb_Up"
        assert annotated is not None
        blank, _ = engine.process(np.zeros((256, 256, 3), dtype=np.uint8))
        assert blank["state"] == "no_hand"
        report = {"fixture": result, "blank": blank, "scope": "local pretrained demo fixture"}
        Path("reports/evidence/docker/cloud-demo.json").write_text(json.dumps(report, indent=2))
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
