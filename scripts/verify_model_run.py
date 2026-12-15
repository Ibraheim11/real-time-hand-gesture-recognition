"""Verify frozen artifacts, isolation and saved notebook without another test inference."""

import ast
import json
from pathlib import Path

import nbformat
import numpy as np

from model.runtime import GestureArtifact
from src.data.acquisition import sha256
from src.training.data import load_partition, verify_data
from src.training.experiments import PRIVATE, PUBLIC, read_json, save_json
from src.training.finalization import EXPORT


def verify():
    report, known = verify_data()
    frozen = read_json(PRIVATE / "freeze.json")
    ledger = read_json(PRIVATE / "test-access.json")
    assert ledger["completed"] and ledger["evaluation_runs_started"] == 1
    assert sha256(EXPORT / "manifest.json") == frozen["manifest_sha256"]
    assert sha256(EXPORT / "classifier.joblib") == frozen["model_sha256"]
    assert sha256(PUBLIC / "m5-test-evaluation.json") == ledger["result_sha256"]
    checksums = read_json(EXPORT / "checksums.json")
    assert all(sha256(EXPORT / name) == digest for name, digest in checksums.items())
    runtime = GestureArtifact.load(EXPORT)
    xv, _ = load_partition("val", report)
    reloaded = GestureArtifact.load(EXPORT)
    np.testing.assert_array_equal(runtime.probabilities(xv), reloaded.probabilities(xv))
    manifests = {
        s: read_json(Path(f"data/processed/m4-m5-negatives/{s}-manifest.json"))
        for s in ("val", "test")
    }
    for field in ("subject", "sample", "raw_hash", "feature_hash"):
        known_values = {r[field] for rows in known.values() for r in rows}
        assert not known_values & {r[field] for rows in manifests.values() for r in rows}
        assert not {r[field] for r in manifests["val"]} & {r[field] for r in manifests["test"]}
    notebook = nbformat.read("notebooks/Final_Project.ipynb", as_version=4)
    cells = [c for c in notebook.cells if c.cell_type == "code"]
    assert [c.execution_count for c in cells] == list(range(1, len(cells) + 1))
    assert not [o for c in cells for o in c.outputs if o.output_type == "error"]
    for cell in cells[1:]:
        assert not any(
            isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(ast.parse(cell.source))
        )
    outputs = json.dumps([c.outputs for c in cells])
    for rows in list(known.values()) + list(manifests.values()):
        for row in rows:
            assert row["subject"] not in outputs and row["sample"] not in outputs
    result = {
        "status": "PASS_LOCAL_M4_M5",
        "test_evaluation_runs": 1,
        "negative_identity_overlap": 0,
        "validation_reload_probabilities": "identical",
        "frozen_artifact_checksums": "PASS",
        "notebook_code_cells": len(cells),
        "notebook_errors": 0,
        "all_imports_first_code_cell": True,
        "identifier_output_audit": "PASS",
        "notebook_sha256": sha256(Path("notebooks/Final_Project.ipynb")),
        "publication": "PRIVATE_PENDING_RELEASE_REVIEW",
        "physical_webcam": "NOT VERIFIED",
    }
    save_json(PUBLIC / "m5-final-verification.json", result)
    print(result)


if __name__ == "__main__":
    verify()
