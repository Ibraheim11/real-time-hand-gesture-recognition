"""Real private-model + licensed detector acceptance; no final test-set access."""

import json
import time
from pathlib import Path

import numpy as np

from model.inference import InferenceEngine, accepted_artifact, decode_image
from model.preprocess import features
from scripts.check_streamlit import check
from scripts.fetch_smoke_assets import fetch
from src.data.acquisition import sha256


def run():
    fetch()
    model = accepted_artifact()
    ledger = Path("model/artifacts/m4-m5/test-access.json")
    before = sha256(ledger)
    rgb = decode_image(Path("data/samples/thumb_up.jpg").read_bytes())
    reports = []
    with InferenceEngine(artifact=model) as engine:
        assert engine.available
        result, annotated = engine.process(rgb)
        assert result["hands"] == 1
        assert result["state"] in ("recognized", "unknown")
        assert annotated.shape == rgb.shape and not np.array_equal(rgb, annotated)
        blank, _ = engine.process(np.zeros((256, 256, 3), np.uint8))
        assert blank["state"] == "no_hand"
        for _ in range(3):
            engine.process(rgb)
        for _ in range(30):
            r, _ = engine.process(rgb)
            reports.append({k: r[k] for k in ("detector_ms", "classifier_ms", "processing_ms")})
        # Landmark extraction uses the same separate reviewed fixture, never project test rows.
        import mediapipe as mp

        detection = engine._detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
        vector = features([[p.x, p.y] for p in detection.hand_landmarks[0]])[None, :]
        for _ in range(5):
            model.probabilities(vector)
        classifier = []
        for _ in range(100):
            t = time.perf_counter()
            model.probabilities(vector)
            classifier.append((time.perf_counter() - t) * 1000)
    assert before == sha256(ledger)
    timings = {
        k: {
            "median": float(np.median([r[k] for r in reports])),
            "p95": float(np.percentile([r[k] for r in reports], 95)),
        }
        for k in reports[0]
    }
    report = {
        "status": "PASS_LOCAL_IMAGE_INFERENCE",
        "fixture": "reviewed Apache-2.0 thumb_up.jpg",
        "model_sha256": sha256(Path("model/artifacts/m4-m5/export/classifier.joblib")),
        "manifest_sha256": sha256(Path("model/artifacts/m4-m5/export/manifest.json")),
        "fixture_result": result,
        "blank_result": blank,
        "warmed_fixture_frames": 30,
        "timings_ms": timings,
        "fixture_processing_throughput_fps": 1000 / timings["processing_ms"]["median"],
        "classifier_probability_calls": 100,
        "classifier_ms_median": float(np.median(classifier)),
        "classifier_ms_p95": float(np.percentile(classifier, 95)),
        "scope": "offline CPU fixture processing; NOT webcam FPS or browser end-to-end timing",
        "test_access_ledger_unchanged": True,
        "physical_webcam": "NOT VERIFIED",
        "streamlit": check(),
    }
    Path("reports/evidence/docker/m6-inference.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
