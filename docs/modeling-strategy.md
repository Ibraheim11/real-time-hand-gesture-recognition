# Proposed modeling strategy

No model was trained in M0. Preferred data is the conditional HaGRIDv2 2D landmark subset in [dataset discovery](dataset-discovery.md). Seed: 42 for sampling, folds and estimators where supported; record nondeterministic library limitations.

1. Freeze taxonomy, split manifest and feature contract after M2 validation. Start with wrist-relative, isotropically scaled 42 features. Do not rotate away direction. No handedness normalization until justified.
2. Fit DummyClassifier (prior baseline), scaled LogisticRegression and RandomForestClassifier. These provide a dummy and two meaningful trained comparisons within CPU/memory constraints.
3. Tune bounded grids using grouped cross-validation inside official training data. Prefer three StratifiedGroupKFold folds when each class has enough subjects, otherwise reduce folds with explicit justification. Limit workers (initially 1–2) and memory. Test data is inaccessible to tuning.
4. Compare candidates on validation macro F1, error profile, latency and model size. Optional SVM, MLP or XGBoost only after the first comparisons pass. SVM calibration and probability estimation add cost; do not treat raw margins as probabilities.
5. Select rejection/calibration using held-out validation subjects; keep a distinct validation subset for model choice and threshold calibration when feasible. Never optimize thresholds on test. If calibrating via CV, its folds must also be grouped.
6. Freeze estimator, hyperparameters, preprocessing and threshold, then train final classifier on official training data. Retain validation for calibration/rejection to avoid a confidence distribution change from refitting train+val. Evaluate test once after freeze.

Scalers and any learned imputation belong inside each CV pipeline. Prefer rejecting malformed landmarks over fabricating missing joints. Training-only reflection or other augmentation must occur after partitioning, with all related samples kept in their original subject group. Neither translation nor scale transform learns from test data.

Export a trusted Joblib pipeline, label mapping, rejection configuration and provenance manifest. Notebook and runtime import the same feature transformer. Add serialization round-trip and training/runtime parity tests before accepting the artifact. Custom-trained classifiers are mandatory; pretrained gesture classifiers do not satisfy that requirement.
