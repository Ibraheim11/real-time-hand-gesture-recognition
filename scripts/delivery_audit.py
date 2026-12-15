"""Read-only frozen-artifact/notebook audit and independent fixture CPU benchmark."""

import ast
import hashlib
import json
import platform
import time
from pathlib import Path

import nbformat
import numpy as np

from model.inference import EXPORT, InferenceEngine, accepted_artifact, decode_image


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    protected = [
        EXPORT / "classifier.joblib",
        EXPORT / "manifest.json",
        Path("model/artifacts/m4-m5/test-access.json"),
        Path("reports/metrics/m5-test-access.json"),
        Path("notebooks/Final_Project.ipynb"),
    ]
    before = {str(p): digest(p) for p in protected}
    accepted = json.loads(Path("reports/metrics/m5-final-verification.json").read_text())
    assert before["notebooks/Final_Project.ipynb"] == accepted["notebook_sha256"]
    assert digest(protected[2]) == digest(protected[3])
    notebook = nbformat.read(protected[-1], as_version=4)
    cells = [c for c in notebook.cells if c.cell_type == "code"]
    for index, cell in enumerate(cells):
        assert cell.execution_count == index + 1
        assert not any(o.output_type == "error" for o in cell.outputs)
        # The first cell contains the recorded IPython magic wrapper.
        tree = ast.parse(cell.source)
        if index:
            assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(tree))
    model = accepted_artifact()
    rgb = decode_image(Path("data/samples/thumb_up.jpg").read_bytes())
    times = []
    with InferenceEngine(artifact=model) as engine:
        assert engine.available
        for _ in range(3):
            engine.process(rgb)
        for _ in range(30):
            start = time.perf_counter()
            result, _ = engine.process(rgb)
            times.append((time.perf_counter() - start) * 1000)
        assert result["state"] == "recognized" and result["label"] == "like"
        blank, _ = engine.process(np.zeros((256, 256, 3), dtype=np.uint8))
        assert blank["state"] == "no_hand"
    assert before == {str(p): digest(p) for p in protected}
    report = {
        "status": "PASS",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "notebook": {
            "code_cells": len(cells),
            "sequential_saved_execution": True,
            "errors": 0,
            "imports_first_code_cell": True,
            "accepted_hash_unchanged": True,
        },
        "protected_sha256": before,
        "model_bytes": (EXPORT / "classifier.joblib").stat().st_size,
        "threshold": model.manifest["threshold"],
        "benchmark": {
            "fixture": "separately reviewed MediaPipe thumb_up.jpg",
            "warmup": 3,
            "frames": 30,
            "wall_ms_median": float(np.median(times)),
            "wall_ms_p95": float(np.percentile(times, 95)),
            "scope": "offline CPU detector, classifier and overlay; not live webcam FPS",
        },
        "fixture_state": result["state"],
        "fixture_label": result["label"],
        "blank_state": blank["state"],
        "training_or_final_test_evaluation": False,
        "physical_webcam": "PASS_DEVELOPER_REPORTED; no numeric live FPS collected",
    }
    Path("reports/evidence/docker/m8-m9-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
