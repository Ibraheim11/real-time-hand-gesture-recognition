"""Preserve accepted EDA, append genuine saved M4/M5 results and execute without refitting."""

import subprocess
from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor


def extend():
    path = Path("notebooks/Final_Project.ipynb")
    notebook = nbformat.read(path, as_version=4)
    marker = "## M4/M5 completed experiments"
    if not any(c.cell_type == "markdown" and marker in c.source for c in notebook.cells):
        first = next(c for c in notebook.cells if c.cell_type == "code")
        first.source = "from IPython.display import Image as DisplayImage\n" + first.source
        if (
            notebook.cells[-1].cell_type == "markdown"
            and "M4 (not executed)" in notebook.cells[-1].source
        ):
            notebook.cells.pop()
        md, code = nbformat.v4.new_markdown_cell, nbformat.v4.new_code_cell
        notebook.cells += [
            md(
                marker + "\nThese cells load genuine saved experiments; they do not retrain models "
                "or repeat test evaluation. Five candidates, three subject-grouped training "
                "folds, seed 42. Bounded searches on the two strongest initial families.\n\n"
                "Regenerate in Docker using `scripts.train_models verify`, `train`, `freeze`, "
                "`evaluate`, then `scripts.model_reports`. Checkpoints are reusable before "
                "test access; after exposure selection is closed. A new experiment requires a "
                "separate preserved run and explicit disclosure of test reuse."
            ),
            code(
                "experiments = json.loads((METRICS / 'm4-experiments.json').read_text())\n"
                "comparison = pd.read_csv(METRICS / 'm4-model-comparison.csv')\n"
                "display(comparison)\n"
                "summary_path = METRICS / 'm4-training-summary.json'\n"
                "training_summary = json.loads(summary_path.read_text())\n"
                "print('Fit seconds:', training_summary['fit_seconds_total'])\n"
                "print('Warnings:', {r['id']: r['warnings'] for r in experiments})\n"
                "fold_summary = json.loads((METRICS / 'm4-grouped-folds.json').read_text())\n"
                "display(pd.DataFrame(fold_summary))\n"
                "display(DisplayImage(filename=str(FIGURES / 'm4-comparison-time.png')))\n"
                "display(DisplayImage(filename=str(FIGURES / 'm4-validation-confusions.png')))"
            ),
            md(
                "### Calibration, model selection and rejection freeze\n"
                "Sigmoid calibration uses training-only subject-grouped out-of-fold responses; "
                "no SVM internal random probability calibration or MLP random early stopping. "
                "Before test access, choose within 0.002 best validation F1 by avoiding support "
                "examples then artifact size. Threshold maximizes validation-negative rejection "
                "subject to 95% known validation coverage. Separate negative partitions exclude "
                "known selected subjects/sample/hashes. Threshold confidence does not establish "
                "reliable open-set recognition."
            ),
            code(
                "frozen_model = json.loads((METRICS / 'm5-freeze.json').read_text())\n"
                "print('Selected:', frozen_model['selected']['family'])\n"
                "print('Parameters:', frozen_model['selected']['parameters'])\n"
                "print('Selection rule:', frozen_model['selection_rule'])\n"
                "print('Validation rejection:', frozen_model['validation_rejection'])\n"
                "calibration = json.loads((METRICS / 'm5-calibration-quality.json').read_text())\n"
                "display(pd.DataFrame(calibration))\n"
                "print('Frozen:', frozen_model['frozen_utc'])"
            ),
            md(
                "### Single frozen held-out evaluation\n"
                "Closed-set metrics include every known test sample. Rejection-aware scores "
                "retain all known samples in the denominator and disclose coverage and "
                "accepted-sample accuracy. No model/policy change follows these results."
            ),
            code(
                "final_test = json.loads((METRICS / 'm5-test-evaluation.json').read_text())\n"
                "print({k:v for k,v in final_test['closed_set'].items() if k not in "
                "('classification_report','confusion_matrix','normalized_confusion_matrix')})\n"
                "display(pd.DataFrame(final_test['closed_set']['classification_report']).T)\n"
                "print('Rejection:', final_test['rejection_aware'])\n"
                "print('Latency:', final_test['latency'])\n"
                "print('Exposure:', json.loads((METRICS / 'm5-test-access.json').read_text()))\n"
                "print('Errors:', json.loads((METRICS / 'm5-error-analysis.json').read_text()))\n"
                "display(DisplayImage(filename=str(FIGURES / 'm5-test-confusions.png')))"
            ),
            md(
                "### Export, reproducibility and limitations\n"
                "Private Joblib export includes ordered schema, labels, confidence policy and "
                "checksums. Reload predictions/probabilities match on all validation samples. "
                "Only trusted local artifacts are loaded. Artifact inspection distinguishes "
                "learned parameters from stored examples. The custom HaGRID agreement is not "
                "standard Creative Commons; publication remains conditional and artifacts stay "
                "untracked. Original/derived rows and IDs are not printed. Static landmarks, "
                "annotation noise, absent aspect correction, source negatives and unverified "
                "physical webcam limit conclusions. M6/M7 remain separate milestones."
            ),
            code(
                "print('Artifact bytes:', frozen_model['artifact_bytes'])\n"
                "print('SHA-256:', frozen_model['model_sha256'])\n"
                "print('Round trip:', frozen_model['roundtrip_predictions_and_probabilities'])\n"
                "audit = json.loads((METRICS / 'm5-artifact-review.json').read_text())\n"
                "print('Artifact review:', audit)"
            ),
        ]
    nbformat.write(notebook, path)
    subprocess.run(["ruff", "format", str(path)], check=True)
    subprocess.run(["ruff", "check", "--fix", str(path)], check=True)
    notebook = nbformat.read(path, as_version=4)
    ExecutePreprocessor(timeout=180, kernel_name="python3").preprocess(
        notebook, {"metadata": {"path": str(Path.cwd())}}
    )
    nbformat.write(notebook, path)
    print("Executed full extended notebook without refitting or repeating final evaluation")


if __name__ == "__main__":
    extend()
