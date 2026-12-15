# Decision log

## Final delivery — December 15, 2026

- D48: User explicitly requested completion of M8–M11 after runtime recovery,
  then explicitly approved publishing the existing repository and merging passing
  milestone PRs. This supersedes earlier no-merge/no-visibility boundaries.
- D49: Scoped elevated Docker access works; no reinstall, permission/security
  changes, TCP API or environment recreation. Existing accepted image retained.
- D50: Preserve the executed M5 notebook byte-for-byte and audit its saved execution
  instead of regenerating accepted results. Benchmark only the separately reviewed
  detector fixture. No retraining or repeated final-test predictions.
- D51: Source-only public delivery includes code, executed notebook and aggregate
  results/notices. Model weights, feature rows, source images and private media
  remain ignored/private. No artifact license permission or cloud deployment claimed.

## M6/M7 — December 13, 2026

- D43: Explicit user approval for M6/M7 from exact accepted f5bbfff; isolate on
  `feature/m6-m7-gesture-application`, draft PR against the training branch. No merge,
  model publication, M8/M9 or deployment authorization.
- D44: Pin model and manifest to accepted hashes before local trusted deserialization;
  verify freeze/threshold/schema. Keep the artifact private and outside build context.
- D45: One session-owned CPU detector, original unmirrored RGB/full-image xy input,
  shared features and frozen .97 policy. No depth, aspect/handedness transformation
  or smoothing. Latest-frame processing, lock-protected counters, teardown cleanup;
  no camera frame persistence or Streamlit calls in the processing thread.
- D46: Reuse accepted Docker image with scoped runtime source/report mounts.
  Real reviewed fixture and blank acceptance are independent of held-out test data.
  Browser helper failed at initialization; physical camera/ICE stays unverified.
- D47: After local runtime acceptance, the developer explicitly confirmed "Camera
  works: all listed checks pass" to the physical webcam checklist. Mark that gate
  PASS_DEVELOPER_REPORTED, retaining no agent-observed screenshot, numeric live FPS
  or detailed ICE claim. Original automated evidence remains unchanged as history.

## M4/M5 recovery — December 13, 2026

- D38: User explicitly authorizes M4/M5 and interrupted-session recovery. Work on
  `feature/m4-m5-model-training` based exactly on accepted cf8f1f6; preserve all
  completed experiments and prior evidence. No M6/M7, merge or visibility change.
- D39: Recovered nine matching completed experiment artifacts; no freeze/test ledger
  or running worker existed. Reuse all fits; new work is grouped calibration,
  isolated negatives, frozen evaluation/export and notebook/reporting.
- D40: Pre-test final-selection rule admits candidates within .002 validation macro
  F1 of best, then avoids stored support examples and minimizes artifact size.
  Include logistic alongside the strongest SVM/forest finalists; select logistic.
- D41: Sigmoid calibration uses training-only grouped OOF scores. Validation-negative
  rejection optimized on fixed .01 threshold grid with >=95% known coverage;
  lowest tie. Freeze .97 and artifact hashes before final test. No refitting after.
- D42: One final evaluation completed; later reporting loads saved results. Export
  remains private/untracked under conditional custom-license review. Source/hashes
  and local-generation instructions are publication-safe packaging for now.

## M2/M3 decisions — December 13, 2026 (Africa/Cairo)

- D30: The attached request accepts M1-R and explicitly approves M2/M3 together.
  Create `feature/m2-m3-data-pipeline` from `6a774aa386038f60492ec99dfa4a5e376c495d6d`.
  Main and draft PR #1 remain unchanged; the new PR targets the foundation branch.
- D31: Reuse the accepted Docker image/lockfile with opt-in scoped source mounts.
  Never use blocked native Windows Python or alter security/global Docker settings.
- D32: Acquire official annotations with reviewed-license hash, resumable ranges,
  archive hash and CRC. Stream JSON into a private disk-backed audit; no complete
  image dataset or archive extraction. Original-image sampling is range-bounded.
- D33: Require exactly one label, box and hand; reject ambiguous association.
  Quarantine candidate subject/image overlap and exact raw/normalized duplicates
  before deterministic seed-42, subject-capped official-partition sampling.
- D34: Version `xy-wrist-maxradius-distances-v1` emits 52 features through one shared
  function. Preserve orientation/mirroring; no depth or inferred handedness.
  Apply no aspect correction without per-image dimensions. Joint angles deferred.
- D35: Same-image diagnostics are a required scientific gate, independent of tests
  and physical webcam delivery. Pending private tensors cannot authorize training.
- D36: Keep all raw/derived rows, subjects, original media and individual overlays
  out of Git. The custom license supplies a conditional adapted-model path with
  notices and same-version terms, but actual weight classification/release needs
  review. No model training, merging, public visibility or deployment is authorized.
- D37: Actual acquisition/validation and 27-image diagnostics completed. Retain all
  nine classes and 14,400 samples in official partitions. Representative indexed
  overlays support semantics/full-image ordering. Record M2/M3 data-ready after
  reproducible artifacts, executed notebook and final checks, with bounded detector,
  aspect and publication limitations. Await separate M4/M5 approval.

Date for all entries: December 12, 2026 (Africa/Cairo).

| ID | Decision | Status and rationale |
| --- | --- | --- |
| D01 | Execute M0 only; explicit approval before M1 | Mandatory user boundary; followed |
| D02 | Static single-hand scope and three distinct prediction states | Mandatory user requirement |
| D03 | Prefer HaGRIDv2-1M official landmark annotations | Proposed; bounded probe supports feasibility; exact license and coordinate contract remain gates |
| D04 | Candidate nine-class mapping in dataset-discovery.md | Proposed; names verified, semantic/quality approval deferred to M2 |
| D05 | Start with 21x2 normalized-image coordinates; discard inference z | Proposed; sampled source landmarks are 2D. Subject to parity validation |
| D06 | Preserve direction; wrist subtraction and single-scalar normalization | Proposed; avoid rotation invariance that could conflate thumbs up/down |
| D07 | Use installed Python 3.12 instead of preferred 3.11 | Proposed for approval; current scikit-learn and NumPy metadata require >=3.12; no interpreter installed or changed |
| D08 | Dummy + Logistic Regression + Random Forest first | Proposed; meets baseline and two-comparison requirement with CPU-friendly methods |
| D09 | Preserve official splits; grouped training CV; validation-only thresholds | Required leakage policy, proposed concrete implementation |
| D10 | Keep validation separate for calibration; final model trained on official train only | Proposed; avoids invalidating tuned confidence thresholds by refitting on validation |
| D11 | Browser WebRTC on localhost is delivery baseline; cloud optional | Proposed; research supports feasibility, actual camera untested |
| D12 | Do not redistribute dataset rows or detector asset until terms reviewed | Interim engineering policy because exact permissions remain unresolved |
| D13 | Overall M0 WARN | Verified discovery complete; unresolved legal/geometry/dependency/runtime evidence |

The preceding entries record M0 decisions. M1 approval was subsequently granted explicitly by the user; the M0 baseline is preserved in Git.

## M1 decisions

| ID | Decision | Status and rationale |
| --- | --- | --- |
| D14 | Python 3.12.10, uv and local .venv; CPU-first | Approved by user; exact dependency set is resolved in uv.lock |
| D15 | Private GitHub development, main baseline, M1 feature branch and PR | Approved; no merge or public visibility change authorized |
| D16 | OpenCV contrib as the sole provider | Chosen because MediaPipe requires it; do not additionally install opencv-python |
| D17 | HaGRID agreement is custom, not CC | Verified from actual English PDF; academic local work viable, public artifact classification remains a review gate |
| D18 | Separately retrieved Apache-2.0 official MediaPipe smoke resources | Official model-card and test-package evidence; payloads remain untracked and hash-pinned |
| D19 | Synthetic infrastructure training only; no gesture model | M1 boundary; explicit unavailable-model behavior prevents fabricated predictions |
| D20 | Windows and Linux hosted CI matrix | Tests the universal lockfile on both target development and likely deployment platforms; no webcam or large data |
| D21 | No optional Plotly/XGBoost | Defer to reduce dependencies and preserve deadline |

M2 requires a new explicit approval. Dataset parity and the public artifact review must not be mistaken for resolved issues.

D22: Actual native-library loads were blocked by Windows Application Control; keep local M1 runtime status BLOCKED, retain failures in test evidence, and do not modify security policy. Preserve work in a draft PR for review and observe hosted CI separately. This does not grant local acceptance, merge approval or M2 authorization.

D23: Initial hosted CI found separate portability/test defects. Add Linux EGL/GLES dependencies, use the actual HandLandmark module export, and replace AppTest's incompatible mock with an actual HTTP/WebSocket app session. Preserve the failed run reference; do not describe hosted failures as local security-policy problems.

## M1-R recovery decisions

- D24: User explicitly approved Docker Linux containers on the existing WSL2 backend as the primary environment, subject to host/organizational policy. Native Windows stays blocked; preserve `.venv` and prior evidence. No security or global resource settings changed.
- D25: Use official Python 3.12.10 slim-bookworm and Astral uv 0.13.7 images pinned by verified digests, with the existing uv.lock. Install required native Linux graphics/audio libraries; no CUDA/deep-learning stack.
- D26: Dedicated Compose project with shared image, non-root UID/GID, localhost ports and scoped persistence. Notebook/worker are opt-in, with conservative memory/thread limits for the 3.7 GiB VM. Jupyter authentication stays enabled.
- D27: Interrupted build output was recovered: package connection timeout, not successful image creation. Resume with ordinary cache, bounded longer retries/timeouts and build-only package cache; do not change versions or prune resources.
- D28: Add only a privacy-preserving receive-frame counter and its concurrency test to distinguish browser preview from server-received media. No gesture predictions or recordings. M2 and final UI remain out of scope.
- D29: Docker Linux acceptance passed: 30 tests with zero skips, actual detector/synthetic fitting/Jupyter/WebRTC script sessions, authenticated notebook and persistence. Native Windows remains blocked; physical browser camera and HaGRID parity remain separate manual/M2 gates. Keep project services stopped after verification.
