"""Build a source-only private deployment snapshot using an explicit allowlist."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "tmp/cloud-deployment"
FILES = [
    "app.py",
    "model/__init__.py",
    "model/inference.py",
    "model/runtime.py",
    "model/preprocess.py",
    "model/hand_detector.py",
    "src/__init__.py",
    "src/cloud.py",
    "src/training/__init__.py",
    "src/training/data.py",
    "src/data/__init__.py",
    "src/data/acquisition.py",
    "src/data/annotations.py",
    "src/data/pipeline.py",
    "src/features/__init__.py",
    "src/features/geometry.py",
    "packages.txt",
    "reports/evidence/m1-assets.json",
    "reports/metrics/m5-freeze.json",
    "reports/metrics/m5-test-evaluation.json",
    "reports/metrics/m2-validation.json",
    "reports/metrics/m4-model-comparison.csv",
    "reports/figures/m5-test-confusions.png",
    "docs/third-party-licenses.md",
    "docs/streamlit-cloud.md",
]
FILES.extend(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "src/ui").glob("*.py"))


def build():
    if DEST.exists():
        raise FileExistsError("Preserve existing snapshot; use a fresh reviewed directory")
    for name in FILES:
        source, target = ROOT / name, DEST / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    shutil.copyfile(ROOT / "requirements-cloud.txt", DEST / "requirements.txt")
    (DEST / ".streamlit").mkdir()
    shutil.copyfile(ROOT / ".streamlit/config.cloud.toml", DEST / ".streamlit/config.toml")
    app = DEST / "app.py"
    content = app.read_text(encoding="utf-8")
    app.write_text('import os\nos.environ["GESTUREAI_CLOUD"] = "1"\n' + content, encoding="utf-8")
    shutil.copyfile(ROOT / "tmp/pdfs/hagrid-en.pdf", DEST / "HaGRID-license.pdf")
    (DEST / "README.md").write_text(
        "# Private GestureAI deployment\n"
        "Source-only snapshot; classifier hosting gate remains open.\n"
        "Deploy app.py with Python 3.12. Do not make this repository public.\n"
        "Model files are governed separately by the actual HaGRID custom agreement.\n",
        encoding="utf-8",
    )
    print(f"Prepared source-only snapshot: {DEST}")


if __name__ == "__main__":
    build()
