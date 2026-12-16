# Static single-hand gesture classifier

> Current-state note (2026-12-16): This card preserves the original academic model and its evaluation. Later local application integration exists; the separately hosted pretrained demonstration does not use these academic metrics. Historical webcam statements below refer to the original milestone. No new evaluation or runtime acceptance is claimed.


Developer: Ibrahem Ashraf Shaldoum, Route Academy AI & Machine Learning Diploma.
M4/M5 completed December 13, 2026 (Africa/Cairo). CPU sklearn 1.10.0; Python 3.12.10.

Selected: StandardScaler + multinomial LogisticRegression (alpha=1, equivalent C=1,
lbfgs, max_iter=2000, seed 42), with training-only subject-grouped OOF sigmoid
calibration. No feature change: `xy-wrist-maxradius-distances-v1`, 52 float32 values.
Class/probability order: call, dislike, fist, like, ok, one, palm, peace, rock.

Official HaGRIDv2-1M accepted split: train 10,800, validation 1,350, test 2,250;
selected subject/sample/raw/feature-hash overlaps zero. Training subjects 4,607;
validation 375; test 676. Exact duplicates are not perceptual-duplicate guarantees.

Single frozen test evaluation: accuracy 0.991111, macro precision 0.991198, macro
recall 0.991111, macro F1 0.991111, weighted F1 0.991111. Twenty closed-set errors;
largest confusion: call -> like, six cases. Per-class metrics/raw and normalized
confusion matrices: `reports/metrics/m5-test-evaluation.json` and aggregate figures.

Threshold 0.97: test coverage 0.952, accepted accuracy 0.998599, all-known correct
and accepted 0.950667; rejection-aware macro F1 0.973632 with rejects retained in
the known denominator. Separate 400 evaluation negatives: rejection 0.66, false
acceptance 0.34. Validation negative rejection 0.64. Confidence is calibrated
closed-set probability, not probability a sample belongs to the known taxonomy.
Open-set rejection is limited, not reliable unknown-gesture recognition.

Classifier-only warmed single-sample predict median/p95: 1.5146/1.7267 ms on this
Docker CPU run. Excludes MediaPipe, shared features, webcam and browser latency;
timings are environment dependent. Private exported model: 54,962 bytes, SHA-256
`4304fa74b6f7609b010c12b974a0df39c9aa87de80bdf58a527404534ae13a83`.
Roundtrip predictions/probabilities identical on all 1,350 validation samples.

`model.runtime.GestureArtifact` validates feature version/dimension/order, class
mapping, sklearn version and hash. It distinguishes recognized, unknown, no_hand,
invalid_landmarks and multiple_hands. No UI or detector integration is claimed.
Existing model/predict.py and foundation Streamlit app remain unchanged for M6/M7.

Limitations: static single-hand poses; automatic source annotations; conservative
filter selection bias; no aspect correction or handedness normalization; orientation
and signed x retained; unknown examples are a small source-domain subset without
same-image negative parity checks. Physical browser webcam remains unverified.
Not intended for safety-critical controls or population-wide accuracy claims.

Publication: PRIVATE/untracked. Selected state contains scaler statistics, 9x52
coefficients, intercepts and sigmoid parameters, not support-vector examples,
images or subject/sample IDs. sklearn calibration also retains CV row indices;
these are local row positions, not source identities or feature values. SVM
candidates retain transformed support examples and must not be distributed as
unrestricted weights. The actual custom HaGRID agreement is not standard CC.
A conditional same-version adapted-material path requires attribution, source/
license/disclaimer and modification notices; learned-weight legal classification
remains uncertain. No author permission is claimed. Publish source/hash reports
and reproducible local generation commands while model release remains under review.
Third-party MediaPipe detector assets and data rows are separate from this model.
