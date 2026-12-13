"""Final local integration audit without model training or test predictions."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from model.inference import EXPORT, accepted_artifact
from src.data.acquisition import sha256


def verify():
    artifact = accepted_artifact()
    suites = list(ET.parse("reports/evidence/docker/m6-m7-tests.xml").getroot().iter("testsuite"))
    totals = {
        key: sum(int(s.attrib[key]) for s in suites)
        for key in ("tests", "errors", "failures", "skipped")
    }
    assert totals["tests"] >= 61 and not any(totals[k] for k in ("errors", "failures", "skipped"))
    assert sha256(Path("model/artifacts/m4-m5/test-access.json")) == sha256(
        Path("reports/metrics/m5-test-access.json")
    )
    m5 = json.loads(Path("reports/metrics/m5-final-verification.json").read_text())
    assert sha256(Path("notebooks/Final_Project.ipynb")) == m5["notebook_sha256"]
    manual = json.loads(Path("reports/evidence/docker/m7-manual-webcam.json").read_text())
    assert manual["status"] == "PASS_DEVELOPER_REPORTED"
    report = {
        "status": "PASS_M6_M7_LOCAL_WITH_ATTRIBUTED_MANUAL_GATE",
        "app_source_sha256": sha256(Path("app.py")),
        "tests": totals,
        "model_sha256": sha256(EXPORT / "classifier.joblib"),
        "manifest_sha256": sha256(EXPORT / "manifest.json"),
        "threshold": artifact.manifest["threshold"],
        "m5_notebook_unchanged": True,
        "test_access_ledger_unchanged": True,
        "webcam_evidence": manual["status"],
        "independent_browser_visual_review": False,
        "numeric_live_fps": "NOT COLLECTED",
        "model_publication": "NOT AUTHORIZED",
        "next_milestone": "await explicit M8/M9 approval",
    }
    Path("reports/evidence/docker/m6-m7-verification.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    verify()
