# M4/M5 reproduction and recovery

> Current-state note (2026-12-16): The accepted run is frozen. The commands below document historical reproduction and recovery, not instructions to repeat the accepted evaluation. Any independent training exercise must be separately authorized, use permitted data and separate outputs, and never modify the original ledger or select using its test set.


Use the accepted Docker image/lockfile, non-root CPU worker, 2 GiB/2 CPUs and one
numerical thread. No data downloads, environment rebuild or Windows Python needed.
All commands use this prefix:

```powershell
docker compose -f compose.yaml -f compose.data.yaml -f compose.training.yaml run --rm worker python -m scripts.train_models verify
```

Replace `verify` with `train`, `freeze`, then `evaluate` **in that order** for a fresh
authorized run. Configuration is `configs/model-training.json`. Existing nine model
checkpoints are hash-validated and reused. `train` is deliberately blocked after
the durable test-access ledger exists. `freeze` reuses the immutable freeze; a
completed `evaluate` returns saved results without predicting test again. An
interrupted test evaluation blocks reuse until its exposure and defect are reviewed.
Never delete the ledger to claim an untouched test set. Preserve separate run
directories for any future experiment and disclose prior exposure.

Reports and notebook use existing experiments, without retraining or re-evaluation:

```powershell
docker compose -f compose.yaml -f compose.data.yaml -f compose.training.yaml run --rm worker python -m scripts.model_reports
docker compose -f compose.yaml -f compose.data.yaml -f compose.training.yaml run --rm worker python -m scripts.extend_model_notebook
docker compose -f compose.yaml -f compose.data.yaml -f compose.training.yaml run --rm worker python -m scripts.verify_model_run
docker compose -f compose.yaml -f compose.data.yaml -f compose.training.yaml run --rm worker python -m pytest -q --junitxml=reports/evidence/docker/m4-m5-tests.xml
```

Training partitions are loaded separately. Three StratifiedGroupKFold folds contain
training subjects only, have all classes and zero subject overlap. Scalers live
inside fold-fitted pipelines. Seed 42; no oversampling. SVM probability=False;
MLP early_stopping=False. Nine experiments: five baselines, two SVM C alternatives,
two forest alternatives. Selection/calibration use training and validation only.
All nine completed experiments from the interrupted session were verified/reused;
none retrained. Original total fit time was 64.69 seconds, excluding overhead.

Three finalists (SVM, forest, logistic) receive sigmoid calibration from training
grouped OOF responses, `ensemble=False`; each base estimator fits all training
rows afterward, without validation fitting. Calibration fits took 0.973, 18.546
and 0.468 seconds. Logistic C=1 is implemented as alpha=1 in locked sklearn 1.10;
this avoids deprecated C without changing regularization. Calibration quality
was reported on validation, not used to retune after test access.

Pre-test selection rule: among calibrated models within 0.002 validation macro F1
of the best, avoid stored support examples, then choose the smallest artifact.
The additional logistic finalist and near-tie rule were declared before test access.
Logistic won: 0.992609 validation macro F1 versus SVM 0.993353, with much smaller
learned-parameter state. Threshold is the best validation-negative rejection on
a fixed 0.01 grid with known validation coverage >=95%, lowest threshold on ties.

Negatives: 100 each of stop, point, peace_inverted, no_gesture in official val/test.
Only valid single-hand rows are used. Known selected subjects, sample IDs and raw/
feature hashes are excluded, as are validation-negative identities from evaluation
negatives. All resulting isolation checks passed. This strict exclusion changes
the negative population and does not establish open-set generalization.

Private artifacts: `model/artifacts/m4-m5/`; negative matrices/identities:
`data/processed/m4-m5-negatives/`. Public reports are aggregate only. The export
directory contains classifier.joblib, manifest.json, label-mapping.json,
feature-schema.json, confidence.json, evaluation.json and checksums.json. Only
locally generated trusted Joblib is loaded; hashes are integrity checks, not a
security boundary for arbitrary external pickle content.

Resume: selected model/policy frozen, one final test evaluation completed, private
export verified, notebook executed. Next action is inspect final evidence/CI and
await explicit M6/M7 approval. Do not rerun training or test predictions.
