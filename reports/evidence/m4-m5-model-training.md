# M4/M5 evidence — December 13, 2026

**PASS for local training, frozen evaluation and export; WARN for public artifact
delivery and unknown rejection.** M6/M7 require separate approval.

Recovered on branch `feature/m4-m5-model-training`, HEAD accepted M2/M3
`cf8f1f648ad9b259cfc6b212da299a883f0212b7`, with unfinished source and nine completed
private checkpoints. No active worker, freeze or test-access marker. GitHub identity
verified as Ibraheim11. Nine model hashes and data/config/dependency fingerprint
validated; all completed fits reused. No acquisition, data preparation or prior
compatibility diagnostics repeated. Runtime/image/lock unchanged. The previous
interruption was an automatic approval-review usage-limit failure; it did not
establish a code/test failure or authorize bypassing review.

Accepted six dataset-artifact hashes and readiness marker verified. 52-feature
contract and nine-class taxonomy unchanged. Three training-subject-grouped folds,
all classes represented and zero fold subject overlaps. Five actual baseline
candidates plus four bounded SVM/forest search alternatives completed previously.

| Baseline | Grouped CV macro F1 mean ± std | Validation macro F1 | Full fit seconds |
| --- | ---: | ---: | ---: |
| Dummy | 0.022222 ± 0 | 0.022222 | 0.002 |
| Logistic | 0.992135 ± 0.001510 | 0.992609 | 0.147 |
| Forest | 0.991761 ± 0.001509 | 0.992616 | 6.643 |
| RBF SVM | 0.993242 ± 0.001510 | 0.993353 | 0.188 |
| MLP | 0.992687 ± 0.001291 | 0.990397 | 4.921 |

All nine fits/CV consumed 64.69 seconds of recorded fitting; elapsed wall time
includes commands, serialization, reporting and interruption. Logistic C=1,
forest 200 trees/depth24/leaf1 and SVM C10/gamma=scale were best within their
families; forest alternatives and SVM C1/C100 did not improve validation.
MLP (128,64), alpha=.001, max_iter400, no random early stopping. Optional histogram
boosting deferred. No convergence warnings were observed in recorded fits/folds.

Three new calibration fits use training-only grouped OOF sigmoid calibration;
SVM internal probability=False. Calibration seconds SVM/forest/logistic:
0.973/18.546/0.468. Validation log loss: 0.115447/0.039198/0.049916;
multiclass summed Brier: 0.014567/0.014766/0.013774. Validation is not claimed
to be an independent final estimate after multiple comparisons.

Rule declared before test: among calibrated candidates within .002 best validation
F1, prefer no stored support examples then smaller artifact. Selected calibrated
logistic (54,962 exported bytes) versus the SVM's tiny F1 advantage. Best parameters:
StandardScaler, LogisticRegression alpha=1 (C1 equivalent), lbfgs, max_iter2000,
seed42. Calibration ensemble=False. Actual selected state inspected; no feature
rows/support vectors/images/source IDs found. CV row-position arrays are retained
by the calibration estimator and disclosed separately from source feature rows.

Validation negatives: 400, 294 subjects; evaluation negatives: 400, 309 subjects;
100 each stop/point/peace_inverted/no_gesture. Subject/sample/raw/feature hashes
are disjoint from selected known partitions and between negative partitions.
Private manifests verified. Missing hands are never valid negative examples.

Threshold .97 maximizes validation-negative rejection on the fixed .01 grid subject
to >=95% known coverage, lowest threshold on ties. Validation known coverage
0.952593, accepted accuracy 0.996890, negative rejection .64. Model, feature schema,
class order, calibration and policy freeze hashes persisted before test features
loaded. Durable test ledger records exactly one final evaluation. No refit,
recalibration or threshold change followed the test. Later report/notebook scripts
load aggregate test results, not test predictions.

Final test: 2,250 samples; accuracy .991111; macro precision .991198; macro recall
.991111; macro/weighted F1 .991111. Rejection-aware: coverage .952, accepted
accuracy .998599, all-known correct-and-accepted .950667, macro F1 .973632.
Held-out unknown rejection .66, false acceptance .34. This limits open-set claims.
Twenty closed-set errors, six call->like. Raw/normalized matrices and all per-class
precision/recall/F1/support are saved, with no private test-image inspection.

Classifier-only warmed latency median/p95 1.5146/1.7267 ms, 100 calls. No detector,
feature or physical webcam timing claim. Model export at
`model/artifacts/m4-m5/export/classifier.joblib`, SHA-256
`4304fa74b6f7609b010c12b974a0df39c9aa87de80bdf58a527404534ae13a83`.
Sidecars include schema/labels/confidence/metadata/evaluation/checksums. Reload
predictions and probabilities identical across all validation rows; hash, sklearn,
feature and label validation reject incompatible/corrupt artifacts. Artifacts stay
private and ignored; source and aggregate results only are eligible for Git.

Notebook extended while preserving accepted EDA, loading genuine experiment outputs
without retraining. Twelve code cells executed top to bottom, zero errors; all
imports first code cell; selected known/negative IDs absent from outputs. Local
kernel emitted unencrypted-TCP warning, no public notebook listener configured.
Figures: model comparison/time, validation confusions, raw/normalized test confusions.

Actual regression/format/dependency results are recorded in
`reports/evidence/docker/m4-m5-tests.xml` and final verification metadata. All 54
existing tests preserved; seven focused model tests added. No project app changes.
CI uses synthetic fixtures, not HaGRID downloads or real model fitting.

Resources: existing 2 GiB/2 CPU worker limits, one numerical thread, sequential real
model fits; no new dependencies, security changes or unrelated Docker cleanup.
Public model release remains a conditional custom-license review, not standard CC
or author permission. Source/local-generation packaging is available. Physical
webcam unverified. Local model/data are ready for M6/M7 after explicit authorization;
34% unknown false acceptance must remain disclosed in the eventual application.

Resume checkpoint: real experiments complete; model/policy frozen; test exposed
once; export verified; notebook executed. Next command for verification:
`python -m scripts.verify_model_run` through the documented Docker prefix. Await
M6/M7 approval; do not retrain or repeat test evaluation. Final commit/PR/exact-commit
hosted CI are supplied on the draft PR and final response, preserving this evidence.
