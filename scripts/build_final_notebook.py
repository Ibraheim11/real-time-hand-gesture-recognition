"""Build and execute the initial final notebook without training or data-row outputs."""

import argparse
import subprocess
from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor


def build(*, execute=True):
    notebook = nbformat.v4.new_notebook()
    md, code = nbformat.v4.new_markdown_cell, nbformat.v4.new_code_cell
    notebook.cells = [
        md(
            "# Real-Time Hand Gesture Recognition\n"
            "Route Academy AI & Machine Learning Diploma — Ibrahem Ashraf Shaldoum.\n\n"
            "M2/M3: inspection, EDA and shared preprocessing. Static single-hand poses only. "
            "No classifier training or performance claims. Seed 42; official partitions retained. "
            "Original images, subject identifiers and feature rows remain private."
        ),
        code(
            "from pathlib import Path\nimport json\nfrom collections import Counter\n"
            "import numpy as np\nimport pandas as pd\nimport matplotlib.pyplot as plt\n"
            "from IPython.display import display\n"
            "from IPython import get_ipython\n"
            "from model.preprocess import features, FEATURE_NAMES, VERSION\n"
            "from src.data.annotations import CLASSES\n"
            "from src.data.pipeline import assert_isolation\n"
            "from src.data.acquisition import sha256\n"
            "get_ipython().run_line_magic('matplotlib', 'inline')\n"
            "ROOT = Path.cwd()\nMETRICS = ROOT / 'reports/metrics'\n"
            "FIGURES = ROOT / 'reports/figures'\nFIGURES.mkdir(parents=True, exist_ok=True)"
        ),
        md(
            "## Dataset loading and source integrity\n"
            "HaGRIDv2-1M annotations. The custom license permits local academic work under "
            "the documented reading; public model release still requires artifact-specific review. "
            "This notebook reads private processed training landmarks and aggregate reports. "
            "The test landmark artifact stays unopened."
        ),
        code(
            "report = json.loads((METRICS / 'm2-validation.json').read_text())\n"
            "acquisition = json.loads((METRICS / 'm2-acquisition.json').read_text())\n"
            "print('Dataset:', report['dataset'])\n"
            "print('Archive SHA-256:', acquisition['sha256'])\n"
            "print('Source:', acquisition['url'])\nprint('CRC:', acquisition['crc'])\n"
            "print('Readiness:', report['status'])\n"
            "processed = ROOT / 'data/processed/hagrid-v2-1m'\n"
            "with np.load(processed / 'train-pending.npz', allow_pickle=False) as source:\n"
            "    train_points = source['landmarks'].copy()\n"
            "    train_labels = source['labels'].copy()\n"
            "print('Private training tensor shape:', train_points.shape)"
        ),
        md(
            "## Dataset inspection and cleaning\n"
            "Require a subject, exactly one box, label and detected hand, 21 finite xy points in "
            "[0,1], a valid box, at least 90% of landmarks inside the box plus 0.05 margin, and "
            "nonzero wrist-relative radius. Multi-hand records are excluded. Reasons are exclusive "
            "by rule precedence. Missing hands are not gesture examples."
        ),
        code(
            "print('Schema field counts:', report['schema_field_counts'])\n"
            "raw = pd.Series(report['raw_records'], name='raw')\n"
            "retained = pd.DataFrame(report['retained']).T\n"
            "display(retained.assign(raw=raw))\n"
            "print('Validation exclusions:', sum(report['exclusions'].values()))\n"
            "print('Quarantined:', sum(report['quarantine_exclusions_disjoint'].values()))"
        ),
        md(
            "## Exploratory data analysis\n"
            "Feature and coordinate exploration below uses training data only. Split sizes are "
            "integrity aggregates. No held-out test values guide feature design. Individual "
            "skeletons and personal media are withheld from public notebook outputs."
        ),
        code(
            "fig, axes = plt.subplots(1, 2, figsize=(13, 4))\n"
            "before = [report['raw_records']['train/' + c] for c in CLASSES]\n"
            "after = [report['retained']['train/' + c]['selected'] for c in CLASSES]\n"
            "pd.DataFrame({'raw training records': before, 'selected hands': after}, index=CLASSES)"
            ".plot.bar(ax=axes[0], rot=45)\n"
            "axes[0].set_ylabel('Count'); axes[0].set_title('Training class balance')\n"
            "pd.Series(report['split_sizes']).plot.bar(ax=axes[1], rot=0)\n"
            "axes[1].set_title('Selected official partitions'); axes[1].set_ylabel('Hands')\n"
            "fig.tight_layout()\n"
            "fig.savefig(FIGURES / 'm2-class-split-distribution.png'); plt.show()"
        ),
        code(
            "reason_counts = Counter()\n"
            "for key, count in report['exclusions'].items():\n"
            "    if key.startswith('train/'):\n"
            "        reason_counts[key.rsplit('/', 1)[1]] += count\n"
            "fig, axes = plt.subplots(1, 2, figsize=(13, 4))\n"
            "if reason_counts:\n    pd.Series(reason_counts).plot.barh(ax=axes[0])\n"
            "axes[0].set_title('Training exclusions'); axes[0].set_xlabel('Records')\n"
            "axes[1].hist(train_points[:, :, 0].ravel(), bins=40, alpha=.6, label='x')\n"
            "axes[1].hist(train_points[:, :, 1].ravel(), bins=40, alpha=.6, label='y')\n"
            "axes[1].legend(); axes[1].set_title('Training image-normalized coordinates')\n"
            "fig.tight_layout(); fig.savefig(FIGURES / 'm2-validation-coordinates.png'); plt.show()"
        ),
        md(
            "## Shared feature engineering\n"
            "The same function serves inference and training. Subtract wrist 0 and divide "
            "by the maximum wrist-to-landmark radius. Flatten landmark 0..20 xy pairs and append "
            "ten pairwise fingertip distances in documented order. Preserve signed x, vertical "
            "direction and in-plane rotation. No z, inferred handedness or aspect correction. "
            "The lack of per-image dimensions is an explicit limitation. Statistical scaling "
            "and classifier fitting belong to M4; they must use training rows only."
        ),
        code(
            "train_features = np.stack([features(p) for p in train_points])\n"
            "assert train_features.shape == (len(train_points), len(FEATURE_NAMES))\n"
            "assert np.isfinite(train_features).all()\n"
            "print('Version:', VERSION, 'Feature dimension:', len(FEATURE_NAMES))\n"
            "fig, ax = plt.subplots(figsize=(12, 4))\n"
            "ax.plot(train_features.mean(0), label='training mean')\n"
            "ax.plot(train_features.std(0), label='training standard deviation')\n"
            "ax.set_xlabel('Feature index')\n"
            "ax.set_title('Aggregate training feature distribution')\n"
            "ax.legend(); fig.tight_layout()\n"
            "fig.savefig(FIGURES / 'm3-feature-distribution.png'); plt.show()"
        ),
        md(
            "## Dataset splitting and leakage checks\n"
            "Official partitions retained. Seed-42 hash priority selects hands within each class "
            "and split with a ten-sample subject cap. Global candidate identities and exact raw/"
            "normalized feature duplicates are checked before sampling. Conflicting groups are "
            "quarantined. Test identities are used only to assert separation."
        ),
        code(
            "manifests = {s: json.loads((processed / (s + '-manifest.json')).read_text()) "
            "for s in ('train', 'val', 'test')}\nassert_isolation(manifests)\n"
            "print('Selected overlap checks:', report['selected_cross_split_overlap'])\n"
            "print('Source groups quarantined:', report['overlap_groups_quarantined'])\n"
            "subject_frequency = Counter(r['subject'] for r in manifests['train'])\n"
            "fig, ax = plt.subplots(figsize=(7, 4))\n"
            "ax.hist(list(subject_frequency.values()), bins=20)\n"
            "ax.set_xlabel('Selected hands per training subject'); ax.set_ylabel('Subjects')\n"
            "fig.tight_layout(); fig.savefig(FIGURES / 'm2-subject-distribution.png'); plt.show()\n"
            "for name, digest in report['artifact_sha256'].items():\n"
            "    assert sha256(processed / name) == digest\n"
            "print('Processed file hashes verified without opening test landmarks.')"
        ),
        md(
            "## Preprocessing conclusions and remaining gates\n"
            "Unit tests do not establish detector parity. Read the actual same-image "
            "compatibility report below. No exact equality is expected between detector versions. "
            "Physical browser webcam verification remains independent. Model release requires "
            "attribution, license/disclaimer links and adapted-material review. "
            "M4/M5 need separate approval."
        ),
        code(
            "parity_path = METRICS / 'm2-compatibility.json'\n"
            "print(json.dumps(json.loads(parity_path.read_text()) if parity_path.exists() else "
            "{'status': 'NOT VERIFIED'}, indent=2))\n"
            "print('Final data readiness:', report['status'])"
        ),
        md("## Model training — M4 (not executed)\n\n## Evaluation — M5 (not executed)"),
    ]
    notebook.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    path = Path("notebooks/Final_Project.ipynb")
    nbformat.write(notebook, path)
    subprocess.run(["ruff", "format", str(path)], check=True)
    subprocess.run(["ruff", "check", "--fix", str(path)], check=True)
    notebook = nbformat.read(path, as_version=4)
    if not execute:
        print(f"Created {path}; execution NOT VERIFIED")
        return
    ExecutePreprocessor(timeout=180, kernel_name="python3").preprocess(
        notebook, {"metadata": {"path": str(Path.cwd())}}
    )
    nbformat.write(notebook, path)
    print(f"Executed {path}; no classifier training")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--create-only", action="store_true")
    build(execute=not parser.parse_args().create_only)
