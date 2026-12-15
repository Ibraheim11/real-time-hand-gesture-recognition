"""Aggregate final evidence; no model fitting and no identifiers in public outputs."""

import ast
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import nbformat
import numpy as np

from model.preprocess import VERSION, features
from src.data.acquisition import sha256
from src.data.pipeline import assert_isolation


def verify():
    metrics = Path("reports/metrics")
    report = json.loads((metrics / "m2-validation.json").read_text())
    assert report["status"] == "PASS_M2_M3_DATA_READY"
    root = Path("data/processed/hagrid-v2-1m")
    manifests = {
        s: json.loads((root / f"{s}-manifest.json").read_text()) for s in ("train", "val", "test")
    }
    assert_isolation(manifests)
    for name, digest in report["artifact_sha256"].items():
        assert sha256(root / name) == digest, name
    for split in ("train", "val"):
        with np.load(root / f"{split}-pending.npz", allow_pickle=False) as raw:
            with np.load(root / f"{split}-features.npz", allow_pickle=False) as transformed:
                assert transformed["features"].shape == (len(manifests[split]), 52)
                assert transformed["version"].item() == VERSION
                np.testing.assert_array_equal(
                    transformed["features"][0], features(raw["landmarks"][0])
                )
    notebook_path = Path("notebooks/Final_Project.ipynb")
    notebook = nbformat.read(notebook_path, as_version=4)
    cells = [c for c in notebook.cells if c.cell_type == "code"]
    assert [c.execution_count for c in cells] == list(range(1, len(cells) + 1))
    assert not [o for c in cells for o in c.outputs if o.output_type == "error"]
    embedded_plots = sum("image/png" in o.get("data", {}) for c in cells for o in c.outputs)
    assert embedded_plots >= 4, "Save actual EDA figures in notebook outputs"
    for cell in cells[1:]:
        assert not any(
            isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(ast.parse(cell.source))
        )
    text_outputs = json.dumps([c.outputs for c in cells])
    for rows in manifests.values():
        for row in rows:
            assert row["subject"] not in text_outputs and row["sample"] not in text_outputs
    reasons = Counter()
    for key, value in report["exclusions"].items():
        reasons[key.rsplit("/", 1)[1]] += value
    suites = list(ET.parse("reports/evidence/docker/m2-tests.xml").getroot().iter("testsuite"))
    summary = {
        "status": "PASS_M2_M3_DATA_READY",
        "raw_candidate_records": report["raw_total"],
        "validation_passed": report["validation_passed_total"],
        "validation_exclusion_reasons": dict(reasons),
        "quarantine_rows": sum(report["quarantine_exclusions_disjoint"].values()),
        "eligible_after_quarantine": sum(r["eligible"] for r in report["retained"].values()),
        "selected": report["selected_total"],
        "split_sizes": report["split_sizes"],
        "selected_subjects": {
            s: len({r["subject"] for r in rows}) for s, rows in manifests.items()
        },
        "selected_overlap": report["selected_cross_split_overlap"],
        "notebook": {
            "executed_code_cells": len(cells),
            "embedded_aggregate_plots": embedded_plots,
            "errors": 0,
            "all_imports_first_code_cell": True,
            "identifier_output_audit": "PASS",
            "sha256": sha256(notebook_path),
        },
        "artifact_integrity": "six hashes and train/val shared-feature samples verified",
        "tests": [s.attrib for s in suites],
        "webcam": "NOT VERIFIED",
        "model_training": "NOT PERFORMED",
    }
    (metrics / "m2-final-verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    verify()
