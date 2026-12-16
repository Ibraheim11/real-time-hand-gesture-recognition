"""Infrastructure acceptance in Linux; retain Windows/M1 evidence unchanged."""

import json
import os
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.check_notebook import execute_smoke_notebook
from scripts.check_streamlit import check as check_streamlit
from scripts.environment_inventory import inventory
from scripts.fetch_smoke_assets import fetch
from scripts.probe_detector import probe
from scripts.synthetic_smoke import run as run_synthetic

OUTPUT = Path("reports/evidence/docker")


def save(name: str, value: dict) -> None:
    (OUTPUT / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    assert sys.platform == "linux" and platform.python_version() == "3.12.10"
    assert os.getuid() != 0, "Acceptance must run as the unprivileged project user"
    subprocess.run(["uv", "pip", "check"], check=True)
    save("installed-packages.json", inventory())
    fetch()
    subprocess.run([sys.executable, "-m", "scripts.prepare_demo"], check=True)
    subprocess.run(["ruff", "check", "."], check=True)
    subprocess.run(["ruff", "format", "--check", "."], check=True)
    subprocess.run(
        [sys.executable, "-m", "pytest", "-q", f"--junitxml={OUTPUT / 'tests.xml'}"], check=True
    )
    suites = list(ET.parse(OUTPUT / "tests.xml").getroot().iter("testsuite"))
    for suite in suites:
        assert int(suite.attrib["tests"]) >= 29, "All original baseline checks must remain"
        assert int(suite.attrib["skipped"]) == 0, "Do not accept skipped baseline checks"
        assert int(suite.attrib["failures"]) == int(suite.attrib["errors"]) == 0
    detector = probe()
    save("detector.json", detector)
    run_synthetic(Path("model/artifacts/m1r-synthetic.joblib"))
    Path("data/processed/m1r-persistence.txt").write_text(
        "Infrastructure persistence probe; no dataset acquired.\n", encoding="utf-8"
    )
    notebook = execute_smoke_notebook(
        OUTPUT / "infrastructure-smoke.ipynb", source=Path("notebooks/infrastructure-smoke.ipynb")
    )
    save("notebook.json", notebook)
    streamlit = check_streamlit()
    assert streamlit["component_names"] and not streamlit["camera_error"]
    save("streamlit.json", streamlit)
    summary = {
        "status": "PASS",
        "platform": platform.platform(),
        "python": platform.python_version(),
        "interpreter": sys.executable,
        "uid": os.getuid(),
        "tests": [s.attrib for s in suites],
        "synthetic_fixture": "PASS; infrastructure only",
        "notebook": notebook,
        "streamlit": streamlit,
        "physical_webcam": "MANUAL GATE; no physical frames observed",
    }
    save("acceptance.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
